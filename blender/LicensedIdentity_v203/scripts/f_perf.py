# ---- stage 2: props, performance (all 21 shots), prop attachments, set animation; camera framings are queued in CAMQ
import props as PR
from perf import child_of, follow, yawM
from hlib import key_hide, show_ranges
rnd = random.Random(201)
def F(t): return 1 + round(t * 60)
def LOC(O_, x, y, z=0.0): return O_ + V((x, y, z))
C_PROP = coll('PROPS')
# ---------------- hero props
PH_L, PH_LS = PR.phone('LeadPhone', C_PROP, U('phone_pay_0.png'))
bpy.data.objects.remove(PH_LS); PH_LS = PR.screen_multi('LeadPhone_Screen', 0.066, 0.143, 0.00448, [U(f'phone_pay_{k}.png') for k in range(7)] + [U('phone_home.png'), U('phone_unavailable.png')], C_PROP, 2.2); PH_LS.parent = PH_L
PH_F, PH_FS = PR.phone('FriendPhone', C_PROP, U('phone_assistant.png'))
PH_S, PH_SS = PR.phone('StreetPhone', C_PROP, U('phone_thief.png'))
TAB, TABS = PR.tablet('Tablet', C_PROP, U('atlas_tablet.png'))
bpy.data.objects.remove(TABS); TABS = PR.screen_multi('Tablet_Screen', 0.168, 0.232, 0.00365, [U('tablet_mockups.png'), U('tablet_contract.png')] + [U(f'tablet_perm_{n}.png') for n in range(5)] + [U('tablet_licensee.png')], C_PROP, 1.8); TABS.parent = TAB
CARD, CARDF = PR.card('Licence', C_PROP, U('licence.png'))
bpy.data.objects.remove(CARDF); CARDF = PR.screen_multi('Licence_Face', 0.0852, 0.0536, 0.00047, [U('licence.png'), U('licence_nomatch.png')], C_PROP, 0.15); CARDF.parent = CARD
PASS, PASSH, PASSP = PR.passport('Passport', C_PROP, U('passport_cover.png'), U('passport_page.png'))
SCAN, SCANE = PR.scanner('Scanner', C_PROP)
WAL = A.place(A.glb('wallet', size=0.11, axis='max'), C_PROP, (0, 0, -30), name='Wallet'); WAL.hide_render = True
# laptop (in-house so the lid can close): base + hinged lid with an atlas screen
LAP = OB.new('Laptop_ROOT', None); C_PROP.objects.link(LAP)
lap_alu = mat_basic('LapAlu', '#A9ADB2', rough=0.3, metal=1.0)
lb = PR._slab('LaptopBase', 0.32, 0.22, 0.012, lap_alu, C_PROP, 0.004); lb.parent = LAP; lb.location = (0, 0, 0.006)
kb_ = PR._slab('LaptopKeys', 0.27, 0.10, 0.001, mat_basic('Keys', '#1C1D20', rough=0.6), C_PROP, 0.001); kb_.parent = LAP; kb_.location = (0, 0.02, 0.0125)
tp = PR._slab('LaptopPad', 0.09, 0.055, 0.0005, mat_basic('Pad', '#8F9398', rough=0.25, metal=0.8), C_PROP, 0.001); tp.parent = LAP; tp.location = (0, -0.065, 0.0123)
LID = OB.new('LaptopHinge', None); C_PROP.objects.link(LID); LID.parent = LAP; LID.location = (0, 0.11, 0.012)
ld = PR._slab('LaptopLid', 0.32, 0.21, 0.006, lap_alu, C_PROP, 0.004); ld.parent = LID; ld.location = (0, 0, 0.105); ld.rotation_euler = (math.radians(90), 0, 0)
ld.location = (0, 0.003, 0.105)
LAPS = PR.screen_multi('Laptop_Screen', 0.295, 0.185, 0.0031, [U('laptop_search.png'), U('laptop_results_ads.png'), U('laptop_results_cctv.png'), U('laptop_bulletin.png')], C_PROP, 2.0); LAPS.parent = ld; LAPS.rotation_euler = (0, 0, 0)
LID.rotation_euler = (math.radians(-12), 0, 0)
# put the laptop on the apartment coffee table (screen toward the couch, +Y), hide the set's GLB laptop + screen
# deleted, not hidden: the preview renderer re-shows every object of a set (a second FINDFACE laptop appeared)
if APT['laptop']: bpy.data.objects.remove(APT['laptop'], do_unlink=True)
bpy.data.objects.remove(APT['lscreen'], do_unlink=True)
LAP.location = LOC(AO, 0, 0.62, 0.42); LAP.rotation_euler = (0, 0, math.radians(180))
# pad + EMP monitor atlases on the office set
PADS = PR.screen_multi('Pad_Screen', 0.12, 0.2, 0.0, [U('pad_idle.png'), U('pad_invalid.png'), U('pad_ok.png')], C_PROP, 2.5)
PADS.location = LOC(OO, OFF['PADX'], OFF['Y0'] + 0.054, 1.25); PADS.rotation_euler = (math.radians(90), 0, math.radians(180))
# ---------------- helper: face / hand points
P_ = 'mixamorig:'
sc.frame_set(1); vl.update()
def _evc(name):
    dg = bpy.context.evaluated_depsgraph_get(); o = OB[name].evaluated_get(dg); me = o.to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), V()) / len(me.vertices); o.to_mesh_clear(); return c
EYE_REL = (RIGO.matrix_world @ RIGO.pose.bones[P_ + 'Head'].matrix).inverted() @ ((_evc('Main_Eye_L') + _evc('Main_Eye_R')) / 2)
def EYES(act, f):
    sc.frame_set(f); M = act.rig.matrix_world @ act.rig.pose.bones[P_ + 'Head'].matrix; return M @ EYE_REL
def BONE(act, bone, f, local=(0, 0, 0)):
    sc.frame_set(f); M = act.rig.matrix_world @ act.rig.pose.bones[P_ + bone].matrix; return M @ V(local)
def HAND(act, side, f): return BONE(act, ('Right' if side == 'R' else 'Left') + 'Hand', f, (0, 0.07, 0))
# ---------------- camera queue: entries (f, kind, data) resolved after the performance is baked (f_cam)
CAMQ = []
DEFER = []          # work that needs the baked rig (eyes / bones): run after a first finalize
def ck(f, loc, tgt, lens, fs=2.8): CAMQ.append((f, loc, tgt, lens, fs))
# loc/tgt may be Vectors or callables f -> Vector (resolved in f_cam)
def rel(fn, d): return lambda f, fn=fn, d=V(d): fn(f) + d
def eyes_of(act, d=(0, 0, 0)): return lambda f, act=act, d=V(d): EYES(act, f) + d
def hand_of(act, side, d=(0, 0, 0)): return lambda f, act=act, side=side, d=V(d): HAND(act, side, f) + d
def obj_at(o, d=(0, 0, 0)): return lambda f, o=o, d=V(d): (sc.frame_set(f), o.matrix_world @ d)[1]
# ---------------- face helpers
SEQ = {'nervous': ['nervous', 'nervous2', 'squint', 'nervous'], 'happy': ['grin', 'happy_peak', 'laugh', 'grin', 'proud_s' if 'proud_s' in CH.EXPR else 'grin'],
       'angry': ['angry_s', 'shout', 'angry_peak', 'shout_O', 'angry_s'], 'fear': ['panic', 'panic2', 'flinch', 'horror', 'panic'],
       'sad': ['sad_s', 'regret_s', 'despair', 'sigh'], 'cold': ['cold', 'cold_blink', 'cold_lid', 'cold_smile'], 'calm': ['calm', 'neutral', 'calm'],
       'confused': ['confused', 'frown_s', 'eyeswide', 'confused']}
def fseq(act, f0, f1, mood, step=18, seed=0):
    r = random.Random(f0 * 7 + seed); names = SEQ[mood]; f = f0; k = r.randint(0, 3)
    while f < f1:
        act.fb(f, names[k % len(names)], 6); k += 1; f += step + r.randint(-3, 4)
def blinks_every(act, f0, f1, mean=170):
    f = f0 + 30
    while f < f1 - 10: act.blink(f); f += int(mean * (0.7 + 0.6 * random.random()))
def head_drift(act, f0, f1, base=(0, 0, 0, 0), amp=(3, 6, 3), step=20, seed=1, lean=0.0):
    r = random.Random(seed + f0); f = f0
    while f <= f1:
        act.body(f, lean + base[0], base[1] + r.uniform(-amp[0], amp[0]), base[2] + r.uniform(-amp[1], amp[1]), base[3] + r.uniform(-amp[2], amp[2])); f += step + r.randint(-4, 4)
OFFSTAGE = lambda a, f: a.stance(f, 0, 0, -60, 0)
# =====================================================================================================================
# S1 · f1–316 · BOOTH HOOK
# =====================================================================================================================
LEAD.stance(1, BO.x - 0.10, BO.y, 0, 0); LEAD.legs(1, 'stool')
def knees(a, f):
    for s, sg in (('L', 1), ('R', -1)): a.handL(s, f, (0.30, sg * 0.13, 0.70), (1.0, -sg * 0.15, -0.3), (0, 0, -1), 1.0, 'low'); a.grip(f, s, 'relaxed')
def stool_grip(a, f):
    for s, sg in (('L', 1), ('R', -1)): a.handL(s, f, (0.07, sg * 0.235, 0.655), (0.15, sg * 0.25, -1.0), (0, -sg, 0), 1.0, 'out'); a.grip(f, s, 'fist')
knees(LEAD, 1); knees(LEAD, 112); stool_grip(LEAD, 128); stool_grip(LEAD, 168); knees(LEAD, 186); knees(LEAD, 316)
FLASHES = [4, 18, 32, 44, 52, 60, 70, 88, 96, 104, 112, 124, 140, 152, 164, 180, 192, 200, 214, 228, 236, 244, 250, 262, 276, 290, 304]
# flash a camera on alternating sides (index chosen by angle)
def cam_near(deg):
    best = None
    for i, (piv, fr, lt) in enumerate(CAMS):
        p = piv.location - BO; a = math.degrees(math.atan2(p.y, p.x)); d = abs((a - deg + 180) % 360 - 180)
        if best is None or d < best[0]: best = (d, i)
    return best[1]
FLASH_EV = []
for k, f in enumerate(FLASHES):
    FLASH_EV.append((f, cam_near([35, -40, 70, -65, 15, -15, 50, -55, 25, -30][k % 10] + (k // 10) * 7)))
def key_flash(i, f, peak=1.0):
    piv, fr, lt = CAMS[i]
    for ff, v in ((f - 1, 0.0), (f, peak), (f + 2, peak * 0.8), (f + 6, 0.0)):
        fr['flash'] = v; fr.keyframe_insert('["flash"]', frame=ff); lt.data.energy = 260.0 * v; lt.data.keyframe_insert('energy', frame=ff)
for f, i in FLASH_EV: key_flash(i, f)
# acting: nervous base, squints on bright flashes, surprised f110, happy f236, smile_L f280; head turns toward flashes
fseq(LEAD, 1, 316, 'nervous', 18)
for f in (44, 96, 152, 200): LEAD.fb(f, 'squint', 4); LEAD.fb(f + 10, 'nervous', 6)
LEAD.fb(108, 'surprise_peak', 6); LEAD.fb(126, 'eyeswide', 8); LEAD.fb(232, 'happy_peak', 6); LEAD.fb(252, 'grin', 8); LEAD.fb(278, 'tempted', 6); LEAD.fb(298, 'grin', 8)
LEAD.blink(60, 200, 300)
for k, (f, i) in enumerate(FLASH_EV):
    p = CAMS[i][0].location - BO; yaw = max(-16, min(16, math.degrees(math.atan2(p.y, p.x)) * 0.18))
    LEAD.body(f + 2, 3, -6 + (k % 3) * 3, yaw, (k % 2) * 2 - 1)
LEAD.body(1, 3, -4, 6, 1); LEAD.body(230, 2, -10, -4, 0); LEAD.body(316, 3, -6, 2, 0)
# holo copies (D1): his head baked at frame 1, cyan fresnel hologram, 12 copies pop at flash frames and drift out
sc.frame_set(1); vl.update()
HOLO_SRC = cast.bake_pose(RIGO, [o for o in MAIN.objects if o.type == 'MESH'], 'HoloHeadSrc', A.lib(), decimate=0.35)
import bmesh
bm = bmesh.new(); bm.from_mesh(HOLO_SRC.data)
ez = EYES(LEAD, 1).z
for v in [v for v in bm.verts if v.co.z < ez - 0.20]: bm.verts.remove(v)
bm.to_mesh(HOLO_SRC.data); bm.free()
hc = sum((v.co for v in HOLO_SRC.data.vertices), V()) / max(1, len(HOLO_SRC.data.vertices)); HOLO_SRC.data.transform(Matrix.Translation(-hc))
holo = bpy.data.materials.new('Holo'); holo.use_nodes = True; Nh = holo.node_tree.nodes; Lh = holo.node_tree.links
for n in list(Nh): Nh.remove(n)
o_ = Nh.new('ShaderNodeOutputMaterial'); fr_ = Nh.new('ShaderNodeLayerWeight'); fr_.inputs['Blend'].default_value = 0.35
em_ = Nh.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (*srgb('#5FF4FF'), 1)
st_ = Nh.new('ShaderNodeMath'); st_.operation = 'MULTIPLY_ADD'; Lh.new(fr_.outputs['Facing'], st_.inputs[0]); st_.inputs[1].default_value = 7.0; st_.inputs[2].default_value = 0.6
Lh.new(st_.outputs[0], em_.inputs['Strength'])
tr_ = Nh.new('ShaderNodeBsdfTransparent'); mx_ = Nh.new('ShaderNodeMixShader')
al_ = Nh.new('ShaderNodeMath'); al_.operation = 'MULTIPLY_ADD'; Lh.new(fr_.outputs['Facing'], al_.inputs[0]); al_.inputs[1].default_value = 0.65; al_.inputs[2].default_value = 0.12
at_ = Nh.new('ShaderNodeAttribute'); at_.attribute_type = 'OBJECT'; at_.attribute_name = '["holo"]'
am_ = Nh.new('ShaderNodeMath'); am_.operation = 'MULTIPLY'; Lh.new(al_.outputs[0], am_.inputs[0]); Lh.new(at_.outputs['Fac'], am_.inputs[1])
Lh.new(am_.outputs[0], mx_.inputs['Fac']); Lh.new(tr_.outputs[0], mx_.inputs[1]); Lh.new(em_.outputs[0], mx_.inputs[2]); Lh.new(mx_.outputs[0], o_.inputs['Surface'])
HOLO_SRC.data.materials.clear(); HOLO_SRC.data.materials.append(holo)
C_DEV = coll('DEVICES')
HOLOS = []
hb = EYES(LEAD, 1) + V((-0.03, 0, -0.04))
for k in range(12):
    f0 = FLASHES[3 + k * 2] if 3 + k * 2 < len(FLASHES) else 250 + k
    a = math.radians(115 + (k * 61.0) % 130); r0, r1 = 0.40, 0.62 + 0.08 * (k % 3); z = hb.z + (-0.25 + 0.5 * ((k * 0.37) % 1.0))
    o = A.place(HOLO_SRC, C_DEV, hb, (0, 0, 0), name=f'Holo{k}'); o['holo'] = 0.0; o.visible_shadow = False
    yaw_ = math.degrees(a) + 180 + rnd.uniform(-40, 40)
    for f, r, s, h in ((f0 - 1, r0, 0.01, 0.0), (f0, r0, 0.7, 1.0), (f0 + 6, r0 + 0.08, 1.05, 1.0), (f0 + 10, r0 + 0.12, 1.0, 1.0), (316, r1, 1.0, 0.85)):
        o.location = V((hb.x + r * math.cos(a), hb.y + r * math.sin(a), z)); o.scale = (s, s, s)
        o.rotation_euler = (0, rnd.uniform(-0.2, 0.2), math.radians(yaw_ + (f - f0) * 0.15)); o['holo'] = h
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('["holo"]', frame=f)
    show_ranges(o, [(f0, 316)])
    HOLOS.append(o)
# camera S1
E_ = eyes_of(LEAD)
ck(1, rel(E_, (0.40, 0.13, -0.03)), rel(E_, (0, 0.0, -0.02)), 85, 2.8)
ck(38, rel(E_, (0.31, 0.10, -0.02)), rel(E_, (0, 0.01, -0.02)), 85, 2.8)
iL = FLASH_EV[3][1]; CL = CAMS[iL][0]
ck(41, obj_at(CL, (-0.60, 0.26, 0.20)), rel(E_, (0, 0, -0.03)), 75, 4)        # over a rig camera + flash (soft fg) onto his face
ck(78, obj_at(CL, (-0.58, 0.10, 0.22)), rel(E_, (0, 0, -0.03)), 78, 4)
ck(81, rel(E_, (0.95, -0.42, -0.28)), rel(E_, (0, 0, -0.08)), 50, 2.8)
ck(124, rel(E_, (0.92, 0.30, -0.22)), rel(E_, (0, 0, -0.08)), 52, 2.8)
ck(126, lambda f: LOC(BO, 0.92, -0.88, 0.72), lambda f: LOC(BO, 0.0, -0.02, 0.90), 32, 4)    # fists on the stool edge + knees
ck(160, lambda f: LOC(BO, 0.95, -0.72, 0.82), lambda f: LOC(BO, 0.0, -0.02, 1.00), 32, 4)
ck(170, lambda f: LOC(BO, 0.60, -0.45, 0.80), rel(E_, (0, 0, -0.1)), 40, 4)
ck(171, lambda f: LOC(BO, 0.55, 0.05, 2.45), lambda f: LOC(BO, 0.0, 0.0, 1.0), 22, 6)            # top-down rise, halo of copies
ck(214, lambda f: LOC(BO, 0.25, 0.10, 3.25), lambda f: LOC(BO, 0.0, 0.0, 1.0), 20, 6)
ck(216, rel(E_, (0.06, -0.46, 0.01)), rel(E_, (0, 0, -0.01)), 70, 2.8)                            # profile ECU -> 40° orbit
ck(258, rel(E_, (0.34, -0.30, 0.0)), rel(E_, (0, 0, -0.01)), 70, 2.8)
MON = OB.get('CartMonitor')
mon_c = (MON.matrix_world @ V((0, 0, 0.28))) if MON else LOC(BO, -0.6, 2.9, 1.28)
# the GLB origin is off-centre: aim at the monitor's real (bounding-box) centre, so the push ends ON the screen, not beside the body
MON_EXT = 0.035
if MON:
    vl.update(); _bb = [m_.matrix_world @ V(c_) for m_ in [MON] + list(MON.children_recursive) if m_.type == 'MESH' for c_ in m_.bound_box]
    if _bb:
        _lo = V(map(min, *_bb)); _hi = V(map(max, *_bb)); mon_c = (_lo + _hi) / 2 + V((0, 0, 0.04))
        _dd = LOC(BO, 0.9, 1.0, 1.45) - mon_c; _dd.z = 0; _dd.normalize()
        MON_EXT = max(_dd.dot(c_ - mon_c) for c_ in _bb) + 0.006
        # the monitor's screen faces the technicians (+Y); the camera comes from -Y: the face image sits flush on the camera-side
        # face and the push ENDS square to it (an oblique end put the monitor's corner across half the frame)
        MON_EXT = (mon_c.y - _lo.y) + 0.006
        print('MONITOR centre', tuple(round(x, 2) for x in mon_c), 'front', round(MON_EXT, 3))
ck(261, lambda f: LOC(BO, 0.9, 1.0, 1.45), lambda f, m=mon_c: m, 35, 5.6)                        # push toward the monitor
ck(316, lambda f, m=mon_c: m + V((0, -0.42, 0)), lambda f, m=mon_c: m, 40, 8)
for nm, loc, e, col in (('CartLight', LOC(BO, -0.4, 2.6, 2.4), 140, '#CFE6FF'), ('CartLight2', LOC(BO, 0.6, 3.4, 1.6), 60, '#FFE2C4')):
    l_ = OB.new(nm, bpy.data.lights.new(nm, 'AREA')); C_BOOTH.objects.link(l_); l_.location = loc; l_.data.size = 1.2; l_.data.energy = e
    l_.data.color = srgb(col); l_.rotation_euler = (LOC(BO, -0.7, 3.1, 0.8) - loc).to_track_quat('-Z', 'Y').to_euler()
# screen on the booth cart monitor (same face-mesh image as EMP's monitor: the S1 -> S2 portal match)
from set_office import plane_uv, img_mat
_d = (LOC(BO, 0.9, 1.0, 1.45) - mon_c); _d.z = 0; _d.normalize()
BMS = plane_uv('BoothMonitorScreen', 0.56, 0.32, C_BOOTH); BMS.location = mon_c + V((0, -MON_EXT, 0))
BMS.rotation_euler = (0, 0, 0)
BMS.data.materials.append(img_mat('BoothMonitorScreen_m', U('emp_monitor.png'), emit=2.4))
# =====================================================================================================================
# S2 · f317–703 · THE DEAL (office): LEAD seated across the desk, EMP behind it
# =====================================================================================================================
DZ = set_office.DESK_Z
VCH = A.place(A.glb('officechair', size=1.05, axis='z'), C_OFF, LOC(OO, 0.0, -0.83, 0), (0, 0, 0), name='VisitorChair')
LEAD.stance(317, OO.x + 0.0, OO.y - 0.80, 0.0, 90); LEAD.legs(317, 'sit')
EMP.stance(317, OO.x + 0.1, OO.y + 0.66, 0.0, -90); EMP.legs(317, 'sit')
cast.set_look([o for o in SUPA[3]], frame=317, **cast.LOOKS['emp'])
TAB_DESK = LOC(OO, 0.0, -0.02, DZ + 0.0035)
def tab_key(f, loc, rz, rx=0.0):
    TAB.location = loc; TAB.rotation_euler = (math.radians(rx), 0, math.radians(rz)); TAB.keyframe_insert('location', frame=f); TAB.keyframe_insert('rotation_euler', frame=f)
tab_key(1, TAB_DESK + V((0.04, 0.30, 0)), 0); tab_key(362, TAB_DESK + V((0.04, 0.30, 0)), 0); tab_key(398, TAB_DESK, 0)
PR.set_state(TABS, 1, 0)
# EMP: hands rest on the desk, then his right hand turns the tablet (on its corner), then rests
def emp_rest(f):
    EMP.handL('R', f, (0.38, -0.18, DZ + 0.02), (1, 0.1, -0.15), (0, 0, -1), 1.0, 'out'); EMP.grip(f, 'R', 'relaxed')
    EMP.handL('L', f, (0.38, 0.22, DZ + 0.02), (1, -0.1, -0.15), (0, 0, -1), 1.0, 'out'); EMP.grip(f, 'L', 'relaxed')
emp_rest(317); emp_rest(355)
for f in range(356, 400, 6):
    sc.frame_set(max(f, 362)); TABc = TAB.matrix_world @ V((0.03, 0.10, 0.004))
    EMP.hand('R', f, TABc + V((0, 0, 0.014)), V((0, -1, -0.12)), V((0, 0, -1)), 1.0, 'out'); EMP.grip(f, 'R', 'flat')
emp_rest(412); emp_rest(703)
head_drift(EMP, 317, 703, (0, 4, 0, 0), (2, 4, 2), 24, 3, lean=6)
EMP.body(356, 24, 16, 0, 0); EMP.body(398, 22, 14, 0, 0); EMP.body(418, 8, 4, 0, 0)
fseq(EMP, 317, 703, 'calm', 22); EMP.fb(640, 'cold_smile', 8)
# LEAD: hands on the desk edge, leaning in; signs with his index fingertip f611-660; grin + nod on "paid"
def lead_desk(f, lean=10):
    LEAD.handL('R', f, (0.50, -0.20, DZ + 0.015), (1, 0.15, -0.1), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'R', 'relaxed')
    LEAD.handL('L', f, (0.50, 0.24, DZ + 0.015), (1, -0.15, -0.1), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'L', 'relaxed')
lead_desk(317); lead_desk(600)
for k, f in enumerate(range(611, 661, 7)):     # fingertip signature strokes on the tablet's signature line
    sc.frame_set(f); TS = TAB.matrix_world @ V((-0.05 + 0.014 * k, -0.06 + 0.006 * math.sin(k * 1.7), 0.006))
    LEAD.hand('R', f, TS + V((-0.035, -0.06, 0.035)), V((0.25, 0.75, -0.6)), V((0, -0.3, -1)), 1.0, 'out'); LEAD.grip(f, 'R', 'point')
PR.set_state(TABS, 600, 1)
lead_desk(668); lead_desk(703)
LEAD.body(317, 12, 4, 0, 0); head_drift(LEAD, 330, 600, (0, 6, 0, 0), (3, 6, 3), 18, 11, lean=12)
LEAD.body(612, 22, 22, 0, 0); LEAD.body(655, 18, 14, 0, 0); LEAD.body(664, 14, -6, 0, 2); LEAD.body(676, 14, 10, 0, 0); LEAD.body(688, 14, -4, 0, -2); LEAD.body(703, 14, 4, 0, 0)
fseq(LEAD, 317, 703, 'happy', 18)
LEAD.fb(330, 'eyeswide', 6); LEAD.fb(452, 'happy_peak', 6); LEAD.fb(486, 'grin', 8); LEAD.fb(530, 'laugh', 6); LEAD.fb(655, 'surprise_peak', 6); LEAD.fb(668, 'happy_peak', 6)
blinks_every(LEAD, 317, 703); blinks_every(EMP, 317, 703, 200)
# "+$" pops above the tablet and the pay counter on LEAD's phone (lying on the desk)
PLUS = []
for k, f in enumerate((525, 550, 575)):
    p = plane_uv(f'PlusDollar{k}', 0.07, 0.035, C_DEV); p.data.materials.append(img_mat('PlusDollar_m', U('plus_dollar.png'), emit=4.0))
    m_ = p.data.materials[0]; Nn = m_.node_tree.nodes; m_.node_tree.links.new(Nn['IMG'].outputs['Alpha'], Nn['Principled BSDF'].inputs['Alpha'])
    base = TAB_DESK + V((-0.05 + 0.05 * k, -0.02, 0.01))
    for ff, dz, s in ((f - 1, 0.0, 0.01), (f, 0.02, 0.6), (f + 6, 0.07, 1.15), (f + 14, 0.11, 1.0), (f + 26, 0.16, 0.9)):
        p.location = base + V((0, 0, dz)); p.scale = (s, s, s); p.rotation_euler = (math.radians(70), 0, 0)
        p.keyframe_insert('location', frame=ff); p.keyframe_insert('scale', frame=ff); p.keyframe_insert('rotation_euler', frame=ff)
    show_ranges(p, [(f, f + 26)]); p.visible_shadow = False; PLUS.append(p)
PH_L.location = LOC(OO, -0.42, -0.18, DZ + 0.0041); PH_L.rotation_euler = (0, 0, math.radians(-8))
PH_L.keyframe_insert('location', frame=1); PH_L.keyframe_insert('rotation_euler', frame=1)
PR.set_state(PH_LS, 1, 0); PR.set_state(PH_LS, 572, 1)
# camera S2
EL = eyes_of(LEAD); EE = eyes_of(EMP)
EMS = OFF['emp_screen']
ck(317, lambda f: OL(0.35, 0.335 + 0.20, DZ + 0.33), lambda f: OL(0.35, 0.335, DZ + 0.33), 45, 8)        # out of EMP's monitor (match of the booth monitor)
ck(340, lambda f: OL(0.70, 0.335 + 0.60, DZ + 0.52), lambda f: OL(0.35, 0.335, DZ + 0.31), 40, 8)   # up and out over EMP's shoulder (the straight pull-back went through it)
ck(345, lambda f: LOC(OO, -0.32, 1.30, 1.62), rel(EL, (0, 0, -0.05)), 50, 2.8)                 # over EMP's soft shoulder onto LEAD
ck(358, lambda f: LOC(OO, -0.24, 1.26, 1.60), rel(EL, (0, 0, -0.05)), 52, 2.8)
ck(361, lambda f: LOC(OO, 0.55, -0.35, 1.05), lambda f: (sc.frame_set(f), TAB.matrix_world.translation + V((0, 0.05, 0.01)))[1], 40, 5.6)    # EMP's hand slides the tablet over
ck(405, lambda f: LOC(OO, 0.35, -0.48, 1.08), lambda f: (sc.frame_set(f), TAB.matrix_world.translation + V((0, 0.02, 0.01)))[1], 40, 5.6)
ck(406, lambda f: TAB_DESK + V((0.02, -0.27, 0.30)), lambda f: TAB_DESK + V((0, -0.05, 0.0)), 50, 8)   # tablet mock-ups
ck(470, lambda f: TAB_DESK + V((-0.01, -0.21, 0.24)), lambda f: TAB_DESK + V((0, -0.05, 0.0)), 50, 8)
ck(471, rel(EL, (-0.26, 0.72, -0.06)), rel(EL, (0, 0, -0.02)), 60, 2.8)   # beside EMP's monitor (the old start was inside it: blue blur)                            # LEAD's face push-in
ck(515, rel(EL, (-0.14, 0.56, -0.05)), rel(EL, (0, 0, -0.02)), 65, 2.8)
ck(516, lambda f: TAB_DESK + V((-0.25, -0.30, 0.38)), lambda f: TAB_DESK + V((0, -0.02, 0.07)), 35, 8)   # "+$" pops
ck(560, lambda f: TAB_DESK + V((-0.18, -0.24, 0.30)), lambda f: TAB_DESK + V((0, -0.02, 0.09)), 35, 8)
ck(561, lambda f: PH_L.location + V((0.10, -0.14, 0.16)), lambda f: PH_L.location, 50, 8)          # pay counter on his phone
ck(610, lambda f: PH_L.location + V((0.07, -0.10, 0.13)), lambda f: PH_L.location, 50, 8)
ck(611, lambda f: TAB_DESK + V((0.28, -0.12, 0.30)), lambda f: TAB_DESK + V((0, -0.06, 0.02)), 40, 8)    # fingertip signature
ck(660, lambda f: TAB_DESK + V((0.22, -0.08, 0.26)), lambda f: TAB_DESK + V((0.01, -0.06, 0.02)), 42, 8)
ck(661, rel(EL, (-0.30, 0.80, 0.05)), rel(EL, (0, 0, -0.03)), 55, 2.8)                              # grin + nod
ck(688, rel(EL, (-0.22, 0.66, 0.04)), rel(EL, (0, 0, -0.03)), 58, 2.8)
W0 = OFF['WALL'][0][1]
ck(690, lambda f: LOC(OO, -0.6, 0.9, 1.6), obj_at(W0), 30, 8)                                      # whip onto the AURA wall ad
ck(703, obj_at(W0, (0, -0.95, 0)), obj_at(W0), 40, 8)   # v203: the whole ad, not a blank orange patch
# =====================================================================================================================
# S3 · f704–885 · BILLBOARD (street)   S4 · 886–1024 ARCADE   S5 · 1025–1250 CAFE   S6 · 1251–1390 MONEY   S7 · 1391–1630 THIEF
# =====================================================================================================================
SY = 5.25
def walk(act, f0, f1, x0, x1, y=SY, yaw=0, kind='walk', sps=1.9):
    act.stance(f0, SO.x + x0, SO.y + y, 0.12, yaw); act.walk(f0, f1, (SO.x + x0, SO.y + y), (SO.x + x1, SO.y + y)); act.walk_cycle(f0, f1, kind, sps)
def arms_swing(act, f0, f1, sps=1.9, amp=0.16):
    """walking arm swing via IK targets near the thighs (opposite to legs)"""
    for f in range(f0, f1 + 1, 6):
        ph = 2 * math.pi * sps / 2 * (f - f0) / 60.0; s = math.sin(ph)
        act.handL('R', f, (0.04 + amp * s, -0.22, 0.86), (0.15 + 0.3 * s, -0.05, -1), (0, 1, 0), 1.0, 'back'); act.grip(f, 'R', 'relaxed')
        act.handL('L', f, (0.04 - amp * s, 0.22, 0.86), (0.15 - 0.3 * s, 0.05, -1), (0, -1, 0), 1.0, 'back'); act.grip(f, 'L', 'relaxed')
walk(LEAD, 704, 774, -1.5, 0.0)
arms_swing(LEAD, 704, 774)
LEAD.stance(775, SO.x + 0.0, SO.y + SY, 0.12, 0); LEAD.legs(775, 'stand')
def arms_down(act, f):
    act.handL('R', f, (0.06, -0.24, 0.84), (0.2, -0.05, -1), (0, 1, 0), 1.0, 'back'); act.grip(f, 'R', 'relaxed')
    act.handL('L', f, (0.06, 0.24, 0.84), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); act.grip(f, 'L', 'relaxed')
arms_down(LEAD, 775); arms_down(LEAD, 818)
# point up at the billboard (right arm), f826-870
BBc = ST['billboard'].matrix_world.translation
for f in (828, 868):
    sc.frame_set(f)
    d = (BBc - LEAD.W(f, 0, 0, 1.5)).normalized()
    LEAD.hand('R', f, LEAD.W(f, 0, -0.18, 1.45) + d * 0.48, d, V((0, 0, 1)).cross(d).normalized() * -1 + V((0, 0, -0.3)), 1.0, 'out'); LEAD.grip(f, 'R', 'point')
arms_down(LEAD, 885)
LEAD.body(704, 2, 0, 0, 0); LEAD.body(760, 2, 2, 4, 0); LEAD.body(776, 0, -14, 18, 2); LEAD.body(790, -2, -30, 22, 0); LEAD.body(806, -4, -34, 18, -2)
LEAD.body(830, -4, -36, 16, 0); LEAD.body(852, -3, -32, 20, 2); LEAD.body(872, -3, -30, 14, 0); LEAD.body(885, 0, -10, 10, 0)
fseq(LEAD, 704, 885, 'happy', 18); LEAD.fb(776, 'surprise_peak', 5); LEAD.fb(796, 'jawdrop', 6); LEAD.fb(812, 'eyeswide', 6); LEAD.fb(834, 'happy_peak', 6); LEAD.fb(856, 'laugh', 6)
LEAD.blink(744, 818)
# S4 arcade: he stands at the window facing it (+Y), palm on the glass f985
LEAD.stance(886, SO.x + 10.25, SO.y + 6.80, 0.12, 90); LEAD.legs(886, 'stand'); arms_down(LEAD, 886); arms_down(LEAD, 975)
for f in (985, 1024):
    LEAD.hand('L', f, LOC(SO, 10.12, 7.19, 1.36), V((0.1, 0, 1)), V((0, 1, 0)), 1.0, 'low'); LEAD.grip(f, 'L', 'flat')   # palm on the glass in front of his chest, elbow bent (the side reach read as a flung arm)
LEAD.body(886, 6, 2, -4, 0); LEAD.body(930, 8, 4, 6, 2); LEAD.body(968, 8, 0, -6, -2); LEAD.body(1000, 10, 2, 4, 0)
fseq(LEAD, 886, 1024, 'happy', 17); LEAD.fb(968, 'tempted', 5); LEAD.fb(990, 'grin', 6); LEAD.blink(940)
# S5 cafe: LEAD seated (faces +Y), FRIEND (SupA) seated across (faces -Y); friend's phone toward LEAD / the lens
CAFE = LOC(SO, 20.0, 5.9)
LEAD.stance(1025, CAFE.x, CAFE.y - 0.62, 0.12, 90); LEAD.legs(1025, 'sit')
EMP.stance(1025, CAFE.x + 0.05, CAFE.y + 0.66, 0.12, -90); EMP.legs(1025, 'sit')
cast.set_look(SUPA[3], frame=1025, **cast.LOOKS['friend'])
TZ = 0.12 + 0.74
def cafe_lead_rest(f):
    LEAD.handL('R', f, (0.40, -0.18, TZ - 0.12 + 0.01), (1, 0.1, -0.2), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'R', 'relaxed')
    LEAD.handL('L', f, (0.40, 0.20, TZ - 0.12 + 0.01), (1, -0.1, -0.2), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'L', 'relaxed')
cafe_lead_rest(1025); cafe_lead_rest(1112)
# hand to mouth laugh (left), f1120-1155, palm 7 cm in front of the mouth
def _d_s5():
    for f in (1122, 1150):
        LEAD.hand('L', f, EYES(LEAD, f) + LEAD.WD(f, (0.13, 0.01, -0.17)), LEAD.WD(f, (0, -0.3, 1)), LEAD.WD(f, (-1, 0, 0)), 1.0, 'out'); LEAD.grip(f, 'L', 'relaxed')
DEFER.append(_d_s5)
cafe_lead_rest(1162)
for f in (1176, 1200):     # point at the friend's phone
    LEAD.handL('R', f, (0.62, -0.06, TZ - 0.12 + 0.20), (1, 0.15, 0.1), (0, 0.2, -1), 1.0, 'out'); LEAD.grip(f, 'R', 'point')
cafe_lead_rest(1212)
# FRIEND holds his phone up toward LEAD (screen to LEAD / camera)
def friend_phone(f, lift=0.0):
    EMP.handL('R', f, (0.28, -0.10, TZ - 0.12 + 0.22 + lift), (0.05, 0.25, 1), (1, 0, 0.15), 1.0, 'low'); EMP.grip(f, 'R', 'phone')
    EMP.handL('L', f, (0.36, 0.20, TZ - 0.12 + 0.01), (1, -0.1, -0.2), (0, 0, -1), 1.0, 'out'); EMP.grip(f, 'L', 'relaxed')
friend_phone(1025); friend_phone(1100, 0.03); friend_phone(1160); friend_phone(1250)
head_drift(EMP, 1025, 1250, (0, 6, 0, 0), (3, 6, 3), 22, 5, lean=4); fseq(EMP, 1025, 1250, 'happy', 22)
LEAD.body(1025, 6, 4, 0, 0); LEAD.body(1110, 14, 8, 4, 0); LEAD.body(1125, 4, -6, -10, 4); LEAD.body(1150, 8, 2, 6, 0); LEAD.body(1190, 10, 6, -4, 0); LEAD.body(1230, 12, 14, 8, 0)
fseq(LEAD, 1025, 1250, 'happy', 16); LEAD.fb(1092, 'eyeswide', 5); LEAD.fb(1124, 'laugh', 5); LEAD.fb(1196, 'happy_peak', 6); blinks_every(LEAD, 1025, 1250, 150)
# S6 money: standing on the sidewalk, phone in his right fist, fist pump f1300-1330, spin f1341-1390
LEAD.stance(1251, SO.x + 24.0, SO.y + 5.0, 0.12, 0); LEAD.legs(1251, 'stand')
def look_phone(act, f, side='R'):
    sg = -1 if side == 'R' else 1
    act.handL(side, f, (0.30, sg * 0.05, 1.22), (0.25, -sg * 0.3, 1), (-0.6, 0, 0.75), 1.0, 'low'); act.grip(f, side, 'phone')
look_phone(LEAD, 1251); look_phone(LEAD, 1292)
LEAD.handL('L', 1251, (0.06, 0.24, 0.84), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); LEAD.grip(1251, 'L', 'relaxed')
for f, z in ((1300, 1.55), (1312, 1.80), (1324, 1.62), (1336, 1.40)):
    LEAD.handL('R', f, (0.18, -0.24, z), (0.1, 0, 1), (-1, 0, 0), 1.0, 'out'); LEAD.grip(f, 'R', 'fist')
# the happy turn on the spot (f1341-1390): smooth (a key every 2 frames, not 36 deg snaps) and the hands re-keyed with the body
# every 4 frames (world-fixed hand targets wrapped his arm behind his hips while he turned)
for f in range(1341, 1391, 2):
    LEAD.stance(f, SO.x + 24.0, SO.y + 5.0, 0.12, 36 + 144 * (f - 1341) / 49.0)
for f in range(1341, 1393, 4): arms_down(LEAD, f)
LEAD.body(1251, 10, 22, 0, 0); LEAD.body(1290, 8, 18, 0, 0); LEAD.body(1306, -4, -14, 0, 4); LEAD.body(1330, -2, -8, 0, -3); LEAD.body(1360, 0, -6, 0, 0)
fseq(LEAD, 1251, 1390, 'happy', 16); LEAD.fb(1272, 'eyeswide', 5); LEAD.fb(1306, 'happy_peak', 5); LEAD.fb(1322, 'laugh', 6)
# the phone in his right hand f1240-1340 (attached under the table edge at f1240 in S5)
# S7 thief: morning walk (+X), the STREET MAN (SupA) walks in (-X) and stops him; phone up; finger jab f1598
walk(LEAD, 1391, 1481, 27.5, 29.4)
arms_swing(LEAD, 1391, 1481)
LEAD.stance(1482, SO.x + 29.4, SO.y + SY, 0.12, 0); LEAD.legs(1482, 'stand'); arms_down(LEAD, 1482); arms_down(LEAD, 1600)
LEAD.stance(1604, SO.x + 29.4, SO.y + SY, 0.12, 0)
LEAD.walk(1604, 1625, (SO.x + 29.4, SO.y + SY), (SO.x + 29.05, SO.y + SY)); LEAD.legs(1604, 'back', 0.0); LEAD.legs(1614, 'back', 1.6); LEAD.legs(1625, 'stand')
for f in (1606, 1630):   # palms up, step back
    LEAD.handL('R', f, (0.28, -0.26, 1.12), (0.6, -0.4, 0.5), (0, 0.2, 1), 1.0, 'out'); LEAD.grip(f, 'R', 'flat')
    LEAD.handL('L', f, (0.28, 0.26, 1.12), (0.6, 0.4, 0.5), (0, -0.2, 1), 1.0, 'out'); LEAD.grip(f, 'L', 'flat')
cast.set_look(SUPA[3], frame=1391, **cast.LOOKS['streetman'])
walk(EMP, 1430, 1480, 32.4, 30.65, y=SY, yaw=180)
for f in range(1430, 1481, 6):
    pass
EMP.stance(1481, SO.x + 30.65, SO.y + SY, 0.12, 180); EMP.legs(1481, 'stand')
for f in (1430, 1481): arms_down(EMP, f)
for f in (1492, 1580):    # phone held up toward LEAD (screen toward LEAD)
    EMP.handL('R', f, (0.40, -0.18, 1.18), (0.7, 0.1, 0.5), (0.3, 0.3, 1), 1.0, 'out'); EMP.grip(f, 'R', 'flat')
for f in (1592, 1625):    # left finger jab toward LEAD, stops 40 cm short
    EMP.handL('L', f, (0.48, 0.10, 1.38), (1, -0.1, 0.05), (0, -0.2, -1), 1.0, 'out'); EMP.grip(f, 'L', 'point')
arms_down(EMP, 1430)
head_drift(EMP, 1482, 1630, (0, 2, 0, 0), (3, 6, 3), 16, 9, lean=4); fseq(EMP, 1430, 1630, 'angry', 16)
LEAD.body(1391, 2, 4, 0, 0); LEAD.body(1440, 2, 2, 6, 0); LEAD.body(1484, 0, 0, 0, 0); LEAD.body(1540, 0, -4, -4, 2); LEAD.body(1600, -4, 2, 0, -3); LEAD.body(1630, -6, 4, 0, 0)
fseq(LEAD, 1391, 1530, 'happy', 18); LEAD.fb(1531, 'grin', 4); LEAD.fb(1545, 'frown_s', 6); LEAD.fb(1562, 'surprise_peak', 6); fseq(LEAD, 1580, 1630, 'confused', 14)
LEAD.fb(1598, 'flinch', 4); blinks_every(LEAD, 1391, 1630)
for nm, loc, tgt, e, col in (('ArcadeFaceLight', LOC(SO, 10.2, 5.4, 2.3), LOC(SO, 10.25, 6.62, 1.6), 90, '#FFE9D6'),
                              ('ThiefFill', LOC(SO, 30.0, 3.4, 2.0), LOC(SO, 30.0, 5.3, 1.5), 160, '#FFEBD8'),
                              ('RallyFill', LOC(RO, 1.5, 7.0, 2.6), LOC(RO, 1.4, 3.0, 1.4), 650, '#FFF3E6')):
    l_ = OB.new(nm, bpy.data.lights.new(nm, 'AREA')); C_ST.objects.link(l_) if 'Rally' not in nm else C_RALLY.objects.link(l_)
    l_.location = loc; l_.data.size = 1.5; l_.data.energy = e; l_.data.color = srgb(col); l_.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
# moving car (S3 pass) and the morning sun sweep (S6c-S7a)
MV = ST['mover']
if MV:
    for f, x in ((704, -40), (845, -5), (870, 3), (900, 14)):
        MV.location = LOC(SO, x, 1.8, 0); MV.keyframe_insert('location', frame=f)   # far lane: the near lane drove through the low camera (f853-865 black)
    set_interp(MV, 'LINEAR')
# the 'storefront' model is a blank navy box from 1.4 m up (read as an empty wall behind the S7 walk): removed, the brick
# facade behind it shows instead
for sn_ in ('Shop0', 'Shop2'):
    if OB.get(sn_): bpy.data.objects.remove(OB[sn_], do_unlink=True)
# the street lamp at x=30 stood between LEAD and the street man (S7 thief two-shot): the lens sat inside it. Moved down the street.
if OB.get('Street_street_lamp_01_30'): OB['Street_street_lamp_01_30'].location.x += 2.2
# S5 palm shot from inside the arcade (f973-1030): the lens sits 5 cm from the game screen/bezel -> black out-of-focus arc. Hide them.
for n_ in ('GameScreen', 'GameScreen_frame'):
    o_ = OB.get(n_)
    if o_: key_hide(o_, 973, True); key_hide(o_, 1031, False)
SUN = ST['sun']
for f, el, az, e in ((1, 50, 150, 4.0), (1340, 50, 150, 4.0), (1395, 14, 100, 3.2), (1630, 18, 105, 3.4)):
    SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); SUN.data.energy = e
    SUN.keyframe_insert('rotation_euler', frame=f); SUN.data.keyframe_insert('energy', frame=f)
# =====================================================================================================================
# S8 · f1631–1815 SEARCH   S9 · 1816–2154 BANK CCTV -> RALLY VIDEO   S10 · 2155–2502 WANTED  (apartment + clip sets)
# =====================================================================================================================
LAPC = LAP.matrix_world.translation.copy()           # laptop base centre on the coffee table
LEAD.stance(1631, AO.x + 0.0, AO.y + 1.16, 0.0, -90); LEAD.legs(1631, 'sit')
KEYZ = LAPC.z + 0.016
def typing(f0, f1, step=5):
    k = 0
    for f in range(f0, f1 + 1, step):
        for s, sg in (('R', -1), ('L', 1)):
            up = 0.012 if (k + (s == 'L')) % 2 else 0.0
            LEAD.hand(s, f, LAPC + V((sg * 0.07 * -1 + 0.01 * math.sin(k), 0.07, 0.0)) + V((0, 0, KEYZ - LAPC.z + 0.03 + up)), V((0, -1, -0.35)), V((0, 0, -1)), 1.0, 'out')
            LEAD.grip(f, s, 'relaxed')
        k += 1
def lap_rest(f):
    for s, sg in (('R', -1), ('L', 1)):
        LEAD.hand(s, f, LAPC + V((sg * -0.10, -0.06, 0.04)), V((0, -1, -0.3)), V((0, 0, -1)), 1.0, 'out'); LEAD.grip(f, s, 'relaxed')
typing(1631, 1765); lap_rest(1775); lap_rest(2154)
LEAD.body(1631, 26, 10, 0, 0); head_drift(LEAD, 1640, 1815, (0, 14, 0, 0), (3, 5, 2), 18, 21, lean=28)
fseq(LEAD, 1631, 1815, 'confused', 18); LEAD.fb(1700, 'frown_s', 6); LEAD.fb(1760, 'annoyed_s', 6); LEAD.fb(1790, 'eyeswide', 5)
blinks_every(LEAD, 1631, 2502)
PR.set_state(LAPS, 1, 0); PR.set_state(LAPS, 1766, 1); PR.set_state(LAPS, 1786, 2)
# bulletin close-ups: the white page at emission 2.0 blew out the photo -> 0.9 from the bulletin on
_lp = LAPS.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for _f, _e in ((1, 2.0), (2245, 2.0), (2246, 0.9)): _lp.default_value = _e; _lp.keyframe_insert('default_value', frame=_f)
for _fc in iter_fcurves(LAPS.data.materials[0].node_tree.animation_data.action):
    for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
# S9 g / S10: horror, finger frozen over the trackpad, hand over mouth, slam f2490
LEAD.body(2091, 18, 6, 0, 0); LEAD.body(2110, 10, 2, 0, -2); LEAD.body(2150, 12, 4, 0, 0)
fseq(LEAD, 2091, 2154, 'fear', 16); LEAD.fb(2105, 'horror', 5)
TPAD = LAPC + V((0, 0.065, 0.0)) * -1 * -1
for f in (2155, 2195, 2240):
    LEAD.hand('R', f, LAPC + V((0.0, 0.10, 0.075)), V((0.0, -0.6, -0.8)), V((0, -0.3, -1)), 1.0, 'out'); LEAD.grip(f, 'R', 'point')
LEAD.hand('R', 2250, LAPC + V((0.0, 0.07, 0.045)), V((0.0, -0.6, -0.8)), V((0, -0.3, -1)), 1.0, 'out'); LEAD.grip(2250, 'R', 'point')
lap_rest(2262)
def _d_s10():
    for f in (2350, 2392):     # hand over mouth (left), 6 cm in front of the lips
        LEAD.hand('L', f, EYES(LEAD, f) + LEAD.WD(f, (0.13, -0.01, -0.17)), LEAD.WD(f, (0, -0.35, 1)), LEAD.WD(f, (-1, 0, 0)), 1.0, 'out'); LEAD.grip(f, 'L', 'relaxed')
DEFER.append(_d_s10)
lap_rest(2405)
for f in (2470, 2484):     # both hands to the lid
    for s, sg in (('R', -1), ('L', 1)):
        LEAD.hand(s, f, LAPC + V((sg * -0.12, -0.11, 0.21)), V((0, -1, 0.2)), V((0, 1, 0)), 1.0, 'out'); LEAD.grip(f, s, 'flat')
for s, sg in (('R', -1), ('L', 1)):
    LEAD.hand(s, 2492, LAPC + V((sg * -0.12, 0.05, 0.05)), V((0, -1, -0.2)), V((0, 0, -1)), 1.0, 'out'); LEAD.grip(2492, s, 'flat')
LID.rotation_euler = (math.radians(-12), 0, 0); LID.keyframe_insert('rotation_euler', frame=1); LID.keyframe_insert('rotation_euler', frame=2484)
LID.rotation_euler = (math.radians(-95), 0, 0); LID.keyframe_insert('rotation_euler', frame=2491)
PR.set_state(LAPS, 2246, 3)
LEAD.body(2155, 20, 14, 0, 0); LEAD.body(2200, 16, 8, -6, 2); LEAD.body(2230, 14, 4, 6, -2); LEAD.body(2290, 20, 16, 0, 0)
LEAD.body(2350, 4, -6, 0, 0); LEAD.body(2400, 6, 2, -4, 2); LEAD.body(2440, 18, 14, 0, 0); LEAD.body(2470, 22, 6, 0, 0); LEAD.body(2492, 26, 10, 0, 0)
fseq(LEAD, 2155, 2502, 'fear', 15); LEAD.fb(2230, 'sad_s', 5); LEAD.fb(2296, 'eyeswide', 5); LEAD.fb(2377, 'horror', 6); LEAD.fb(2454, 'surprise_peak', 5); LEAD.fb(2470, 'horror', 5)
# ---- S9 bank (CCTV) with the hoodie copy (DOUBLE in 'hoodie' mode)
for o in DMP.values():
    if o.type == 'MESH': o['hoodie'] = 0.0
hood = bpy.data.materials['Dbl_Shirt']; Nh2 = hood.node_tree.nodes; Lh2 = hood.node_tree.links; Ph2 = Nh2['Principled BSDF']
src2 = Ph2.inputs['Base Color'].links[0].from_socket
ah = Nh2.new('ShaderNodeAttribute'); ah.attribute_type = 'OBJECT'; ah.attribute_name = '["hoodie"]'
mh = Nh2.new('ShaderNodeMix'); mh.data_type = 'RGBA'; Lh2.new(ah.outputs['Fac'], mh.inputs['Factor']); Lh2.new(src2, mh.inputs[6]); mh.inputs[7].default_value = (*srgb('#1E2124'), 1)
Lh2.new(mh.outputs[2], Ph2.inputs['Base Color'])
DSHIRT = OB['Dbl_Shirt']
def hoodie(f, v):
    DSHIRT['hoodie'] = v; DSHIRT.keyframe_insert('["hoodie"]', frame=f)
hoodie(1, 1.0); hoodie(2154, 1.0); hoodie(2155, 0.0)
DBL.stance(1, KO.x - 0.25, KO.y + 2.28, 0.0, 90); DBL.legs(1, 'stand')
BUN = BANK['bundles']; DUF = BANK['duffel']
def dbl_sweep(f, k):
    DBL.handL('R', f, (0.48, -0.15 + 0.05 * k, 1.17), (1, 0.4, -0.2), (0, 0, -1), 1.0, 'out'); DBL.grip(f, 'R', 'cup')
    DBL.handL('L', f, (0.48, 0.20 - 0.05 * k, 1.17), (1, -0.4, -0.2), (0, 0, -1), 1.0, 'out'); DBL.grip(f, 'L', 'cup')
for k, f in enumerate(range(1816, 1905, 11)): dbl_sweep(f, k % 4)
for k, b in enumerate(BUN):     # bundles slide off the counter edge (toward the duffel) and drop in
    f0 = 1840 + k * 7; p0 = b.location.copy(); p1 = V((p0.x, KO.y + 2.62, p0.z)); p2 = DUF.location + V((rnd.uniform(-0.1, 0.1), 0, 0.12))
    for ff, p in ((1, p0), (f0, p0), (f0 + 8, p1), (f0 + 16, p2)):
        b.location = p; b.keyframe_insert('location', frame=ff)
    show_ranges(b, [(1, f0 + 16)])
DBL.body(1816, 18, 20, 0, 0); head_drift(DBL, 1830, 1905, (0, 18, 0, 0), (2, 6, 2), 14, 31, lean=18)
DBL.body(1906, 6, -12, -30, 0); DBL.body(1915, 6, -14, -34, 0)          # looks up at the camera, then freeze
fseq(DBL, 1816, 1905, 'cold', 18); DBL.fb(1906, 'cold', 4)
# ---- rally: the copy shoves through the crowd and knocks a sign (freeze before any contact)
DBL.stance(1956, RO.x + 2.6, RO.y + 2.0, 0.0, 150); DBL.walk(1956, 2040, (RO.x + 2.6, RO.y + 2.0), (RO.x + 1.1, RO.y + 2.9)); DBL.walk_cycle(1956, 2040, 'stride', 2.2)
DBL.stance(2041, RO.x + 1.1, RO.y + 2.9, 0.0, 150); DBL.legs(2041, 'stand')
for f in range(1956, 2040, 8):
    DBL.handL('R', f, (0.42, -0.25, 1.15), (1, -0.2, 0.1), (-0.2, 1, 0), 1.0, 'out'); DBL.grip(f, 'R', 'flat')
    DBL.handL('L', f, (0.40, 0.25, 1.15), (1, 0.2, 0.1), (-0.2, -1, 0), 1.0, 'out'); DBL.grip(f, 'L', 'flat')
for f in (2048, 2060, 2154):
    DBL.handL('R', f, (0.55, -0.05, 1.52), (1, 0.2, 0.4), (0, 0.4, -1), 1.0, 'out'); DBL.grip(f, 'R', 'flat')
    DBL.handL('L', f, (0.10, 0.26, 0.95), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); DBL.grip(f, 'L', 'relaxed')
fseq(DBL, 1956, 2154, 'cold', 18); DBL.body(1956, 10, 0, 0, 0); DBL.body(2048, 14, 4, 0, 0); DBL.body(2060, 14, 4, 0, 0)
SIGN = RALLY['signs'][0]; sc.frame_set(1)
SIGN.location = LOC(RO, 1.05, 3.55, 2.15); SIGN.rotation_euler = (0, 0, math.radians(200)); SIGN.keyframe_insert('location', frame=1); SIGN.keyframe_insert('rotation_euler', frame=1)
SIGN.keyframe_insert('location', frame=2052); SIGN.keyframe_insert('rotation_euler', frame=2052)
SIGN.location = LOC(RO, 1.15, 3.75, 2.05); SIGN.rotation_euler = (math.radians(-28), math.radians(12), math.radians(205))
SIGN.keyframe_insert('location', frame=2064); SIGN.keyframe_insert('rotation_euler', frame=2064)
# camera S8-S10
EA = eyes_of(LEAD)
PANE = APT['pane']
ck(1631, lambda f: LOC(AO, 0.50, -6.0, 1.75), lambda f: LOC(AO, 0.2, 0.8, 0.95), 35, 8)        # dusk window, warm practicals
ck(1660, lambda f: LOC(AO, 0.50, -3.0, 1.55), lambda f: LOC(AO, 0.2, 0.8, 0.95), 35, 8)
ck(1675, lambda f: LOC(AO, 0.45, -1.6, 1.35), lambda f: LOC(AO, 0.1, 0.9, 0.85), 32, 8)        # through the pane
key_hide(PANE, 1665, True); key_hide(PANE, 2502, False)
ck(1676, rel(EA, (0.20, 0.26, 0.10)), lambda f: LSC(f) + V((0, 0, -0.04)), 35, 8)   # over his shoulder onto the screen + typing hands (low close-ups ran into his knees)
ck(1720, rel(EA, (0.16, 0.22, 0.08)), lambda f: LSC(f) + V((0, 0, -0.04)), 38, 8)
ck(1721, rel(EA, (-0.05, -0.72, -0.10)), rel(EA, (0, 0, -0.02)), 60, 2.8)                       # face, cool screen fill
ck(1765, rel(EA, (0.12, -0.55, -0.08)), rel(EA, (0, 0, -0.02)), 62, 2.8)
LSC = lambda f: (sc.frame_set(f), LAPS.matrix_world.translation.copy())[1]
LSN = lambda f: (sc.frame_set(f), (LAPS.matrix_world.to_3x3() @ V((0, 0, 1))).normalized())[1]
ck(1766, rel(EA, (-0.26, 0.32, 0.15)), LSC, 40, 8)                       # results grid over his shoulder (in front of the screen the camera hit his hands)
ck(1800, rel(EA, (-0.12, 0.18, 0.07)), lambda f: LSC(f) + V((-0.04, 0, 0.02)), 55, 8)
ck(1815, rel(EA, (-0.08, 0.12, 0.05)), lambda f: LSC(f) + V((-0.045, 0, 0.025)), 70, 8)
CM = BANK['cctv_mark']
ck(1816, lambda f, c=CM: c, lambda f: LOC(KO, -0.1, 2.3, 1.2), 14, 11)                         # CCTV fisheye corner (PTZ zoom)
ck(1860, lambda f, c=CM: c, lambda f: LOC(KO, -0.15, 2.4, 1.15), 18, 11)
ck(1905, lambda f, c=CM: c, lambda f: LOC(KO, -0.25, 2.5, 1.15), 34, 11)
ck(1912, lambda f, c=CM: c, rel(eyes_of(DBL), (0, 0, 0)), 70, 11)
ck(1955, lambda f, c=CM: c, rel(eyes_of(DBL), (0, 0, 0)), 72, 11)
ck(1956, lambda f: LOC(RO, 1.0, 7.6, 1.7), rel(eyes_of(DBL), (0, 0, -0.25)), 26, 5.6)          # rally phone video (handheld), on the double
ck(2000, lambda f: LOC(RO, 1.4, 6.8, 1.62), rel(eyes_of(DBL), (0, 0, -0.15)), 30, 5.6)   # tracks him (a fixed point pushed onto a crowd face)
ck(2045, lambda f: LOC(RO, 1.6, 6.0, 1.65), lambda f: LOC(RO, 1.15, 3.1, 1.55), 34, 5.6)
ck(2090, lambda f: LOC(RO, 1.6, 5.6, 1.66), lambda f: LOC(RO, 1.15, 3.2, 1.6), 40, 5.6)
ck(2091, lambda f: LSC(f) + LSN(f) * 0.14, LSC, 50, 8)                                          # pull out of the laptop
ck(2110, lambda f: LSC(f) + LSN(f) * 0.30, LSC, 50, 8)                                          # ...stays on the screen until the cut (the move to his face passed through his arm)
ck(2112, rel(EA, (0.10, -0.62, -0.10)), rel(EA, (0, 0, -0.02)), 55, 2.8)
ck(2154, rel(EA, (0.05, -0.50, -0.08)), rel(EA, (0, 0, -0.02)), 60, 2.8)
ck(2155, rel(EA, (0.22, 0.20, 0.06)), lambda f: LAPC + V((0, 0.06, 0.03)), 45, 8)  # over his shoulder: finger frozen over the pad (the low spot was inside his knees)
ck(2200, rel(EA, (0.18, 0.18, 0.05)), lambda f: LAPC + V((0, 0.06, 0.03)), 48, 8)
ck(2201, rel(EA, (-0.08, -0.52, -0.20)), rel(EA, (0, 0, -0.06)), 55, 2.8)   # v202: eye level (from above, the moustache tip's paint seam read as a broken yellow chunk)
ck(2245, rel(EA, (-0.05, -0.47, -0.18)), rel(EA, (0, 0, -0.06)), 58, 2.8)
# v203 director audit: the bulletin was full-screen ~2.5 s. Now <= 1 s inserts that keep the laptop bezel in frame,
# intercut with MAIN's reaction.
ck(2246, rel(EA, (0.18, 0.16, 0.10)), LSC, 45, 8)                                                   # bulletin insert 1: over his shoulder, the laptop in his hands
ck(2290, rel(EA, (0.16, 0.14, 0.09)), LSC, 48, 8)
ck(2291, rel(EA, (0.25, -0.50, -0.10)), rel(EA, (0, 0, -0.06)), 55, 2.8)                            # his reaction
ck(2320, rel(EA, (0.20, -0.48, -0.10)), rel(EA, (0, 0, -0.06)), 58, 2.8)
ck(2321, rel(EA, (0.14, 0.12, 0.08)), lambda f: LSC(f) + V((0.075, 0, 0.01)), 52, 8)   # his photo on it, over his shoulder (0.26 m off the screen put the lens inside his head)
ck(2345, rel(EA, (0.12, 0.10, 0.07)), lambda f: LSC(f) + V((0.075, 0, 0.01)), 55, 8)
ck(2346, rel(EA, (0.40, -0.45, -0.08)), rel(EA, (0, 0, -0.05)), 50, 2.8)                      # arc to his face, hand over mouth
ck(2395, rel(EA, (-0.10, -0.62, -0.06)), rel(EA, (0, 0, -0.05)), 55, 2.8)
ck(2396, rel(EA, (0.18, 0.16, 0.10)), lambda f: LSC(f) + V((-0.02, 0, -0.01)), 45, 8)   # WANTED insert, over his shoulder
ck(2430, rel(EA, (0.16, 0.14, 0.09)), lambda f: LSC(f) + V((-0.02, 0, -0.01)), 48, 8)
ck(2431, rel(EA, (-0.20, -0.52, -0.12)), rel(EA, (0, 0, -0.06)), 55, 2.8)                           # his reaction
ck(2465, rel(EA, (-0.15, -0.48, -0.12)), rel(EA, (0, 0, -0.06)), 58, 2.8)
ck(2466, rel(EA, (0.30, -0.40, -0.02)), rel(EA, (0, 0, -0.02)), 60, 2.8)                       # eyes wide -> slam (lid wipes the lens)
ck(2476, rel(EA, (0.28, -0.38, -0.02)), rel(EA, (0, 0, -0.02)), 62, 2.8)
ck(2485, rel(EA, (0.27, -0.37, -0.02)), rel(EA, (0, 0, -0.02)), 62, 2.8)   # v203: the 7-frame knee insert removed (it read as an empty frame)
ck(2486, lambda f: LAPC + V((0.12, -0.55, 0.58)), lambda f: LAPC + V((0, 0.30, 0.62)), 30, 5.6)   # from the screen side, framing his face and hands over the closing lid
ck(2502, lambda f: LAPC + V((0.08, -0.48, 0.54)), lambda f: LAPC + V((0, 0.28, 0.58)), 32, 5.6)   # v203: his head in frame (it cut at the neck)
# =====================================================================================================================
# S11–S20 · OFFICE in real time (LEAD, EMP, guards, DOUBLE)
# =====================================================================================================================
def OL(x, y, z=0.0): return LOC(OO, x, y, z)
Y0o = OFF['Y0']; EXo = OFF['EX']; PADX = OFF['PADX']
DOOR = OFF['door']; DOOR_Y0 = DOOR.location.y
def door_key(f, open_):
    DOOR.location.y = DOOR_Y0 + (1.7 if open_ else 0.0); DOOR.keyframe_insert('location', frame=f)
door_key(1, False); door_key(2502, False); door_key(2503, True); door_key(2600, True); door_key(2625, False)   # already open as the shot starts (the closed glass put a glare across his eyes)
door_key(3533, False); door_key(3548, True); door_key(5560, True); door_key(5590, True); door_key(5612, False)
cast.set_look(SUPA[3], frame=2503, **cast.LOOKS['emp'])
EMP.stance(2503, OO.x + 0.1, OO.y + 0.66, 0.0, -90); EMP.legs(2503, 'sit')
emp_rest(2503); emp_rest(2740)
head_drift(EMP, 2503, 3529, (0, 6, 0, 0), (2, 4, 2), 26, 41, lean=6); fseq(EMP, 2503, 3529, 'calm', 24)
# S11: shoves the door (f2516), strides to the desk, palms slap the desk f2637
LEAD.stance(2503, OO.x - 7.35, OO.y - 0.1, 0.0, 0); LEAD.legs(2503, 'stand')
arms_down(LEAD, 2503); arms_down(LEAD, 2540); arms_down(LEAD, 2545)   # he walks in through the open door (the held door-push read as an arm flung sideways)
LEAD.stance(2546, OO.x - 3.6, OO.y - 0.35, 0.0, -5)
LEAD.walk(2546, 2628, (OO.x - 3.6, OO.y - 0.35), (OO.x - 0.05, OO.y - 0.80)); LEAD.walk_cycle(2546, 2628, 'stride', 2.3)
arms_swing(LEAD, 2546, 2628, 2.3, 0.2)
LEAD.stance(2629, OO.x + 0.0, OO.y - 0.80, 0.0, 90); LEAD.legs(2629, 'stand')
def palms_desk(f, lean=22):
    LEAD.handL('R', f, (0.42, -0.30, DZ + 0.016), (0.9, -0.25, 0), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'R', 'flat')
    LEAD.handL('L', f, (0.42, 0.30, DZ + 0.016), (0.9, 0.25, 0), (0, 0, -1), 1.0, 'out'); LEAD.grip(f, 'L', 'flat')
LEAD.handL('R', 2630, (0.36, -0.30, DZ + 0.22), (0.9, -0.25, 0), (0, 0, -1), 1.0, 'out'); LEAD.handL('L', 2630, (0.36, 0.30, DZ + 0.22), (0.9, 0.25, 0), (0, 0, -1), 1.0, 'out')
palms_desk(2637); palms_desk(2749)
LEAD.body(2503, 4, 0, 0, 0); LEAD.body(2546, 8, -2, 0, 0); LEAD.body(2600, 8, 2, 0, 0); LEAD.body(2629, 16, 6, 0, 0); LEAD.body(2637, 26, 10, 0, 0)
head_drift(LEAD, 2645, 2749, (0, 8, 0, 0), (3, 8, 4), 14, 51, lean=24)
fseq(LEAD, 2503, 2749, 'angry', 14); LEAD.fb(2594, 'angry_peak', 5); LEAD.fb(2637, 'shout', 4); LEAD.fb(2660, 'shout_O', 5); LEAD.fb(2700, 'angry_peak', 5)
blinks_every(LEAD, 2503, 5634, 160)
# S12: EMP slides the tablet over (f2750-2790), contract, permission rows ticked by EMP's index finger
tab_key(2749, TAB_DESK + V((0.05, 0.22, 0)), 0); tab_key(2752, TAB_DESK + V((0.05, 0.22, 0)), 0); tab_key(2792, TAB_DESK + V((0, -0.10, 0)), 0)
for f in (2752, 2772, 2792):
    sc.frame_set(f); TABc = TAB.matrix_world @ V((0.0, 0.125, 0.004))
    EMP.hand('R', f, TABc + V((0.02, 0.03, 0.012)), V((0, -1, -0.1)), V((0, 0, -1)), 1.0, 'out'); EMP.grip(f, 'R', 'flat')
emp_rest(2810)
PR.set_state(TABS, 2749, 1); PR.set_state(TABS, 2940, 2)
ROW_Y = [0.062, 0.022, -0.018, -0.058]          # tablet-local y of the 4 rows (top -> bottom)
for k, fT in enumerate((3014, 3060, 3112, 3202)):
    sc.frame_set(fT); RP = TAB.matrix_world @ V((-0.055, ROW_Y[k], 0.006))
    for ff, up in ((fT - 14, 0.07), (fT - 2, 0.012), (fT + 4, 0.012), (fT + 14, 0.08)):
        EMP.hand('R', ff, RP + V((0.02, 0.06, 0.04 + up)), V((-0.2, -0.75, -0.65)), V((0, 0.3, -1)), 1.0, 'out'); EMP.grip(ff, 'R', 'point')
    PR.set_state(TABS, fT, 3 + k)
emp_rest(3226)
EMP.body(2760, 18, 14, 0, 0); EMP.body(3000, 22, 18, 0, 0); EMP.body(3220, 8, 6, 0, 0)
EMP.fb(2789, 'cold_smile', 8); EMP.fb(3014, 'calm', 6); EMP.fb(3112, 'cold_smile', 6)
palms_desk(2750); palms_desk(3240)
LEAD.body(2760, 22, 12, 0, 0); head_drift(LEAD, 2770, 3240, (0, 8, 0, 0), (2, 4, 2), 18, 61, lean=18)   # less head pitch: at 16+6 deg the rig folded his forehead
fseq(LEAD, 2750, 2890, 'angry', 16); fseq(LEAD, 2891, 3240, 'calm', 16)   # 'confused' folded his brows into bulges at f3165
for f, n in ((2851, 'confused'), (3014, 'eyeswide'), (3060, 'confused'), (3112, 'regret_s'), (3160, 'regret_peak'), (3202, 'despair')): LEAD.fb(f, n, 5)
# holo icons lift off the tablet at each tick (cyan)
ICONS = []
for k, (nm, fT) in enumerate((('icon_face', 3014), ('icon_voice', 3060), ('icon_print', 3112), ('icon_name', 3202))):
    p = plane_uv(f'HoloIcon{k}', 0.07, 0.07, C_DEV); m_ = img_mat(f'{nm}_m', U(nm + '.png'), emit=6.0)
    Nn = m_.node_tree.nodes; m_.node_tree.links.new(Nn['IMG'].outputs['Alpha'], Nn['Principled BSDF'].inputs['Alpha']); p.data.materials.append(m_)
    sc.frame_set(fT); RP = TAB.matrix_world @ V((0.06, ROW_Y[k], 0.01))
    for ff, dz, s in ((fT - 1, 0.0, 0.01), (fT + 2, 0.02, 0.8), (fT + 10, 0.09, 1.2), (fT + 28, 0.18, 1.0)):
        p.location = RP + V((0, 0, dz)); p.scale = (s, s, s); p.rotation_euler = (math.radians(75), 0, 0)
        p.keyframe_insert('location', frame=ff); p.keyframe_insert('scale', frame=ff); p.keyframe_insert('rotation_euler', frame=ff)
    show_ranges(p, [(fT, fT + 28)]); p.visible_shadow = False; ICONS.append(p)
# S13: grab the tablet (two hands on the edges f3264), shake it, put it down during S13d, flat palm to chest f3440
sc.frame_set(3250); TW = TAB.matrix_world.copy()
for f in (3252, 3264):
    for s, sg in (('R', -1), ('L', 1)):
        sc.frame_set(f); e_ = TAB.matrix_world @ V((sg * -0.098 * -1, 0.0, 0.0))
        LEAD.hand(s, f, TAB.matrix_world @ V((sg * 0.1, -0.02, 0.0)), V((0, 1, 0.3)), V((-sg, 0, 0)), 1.0, 'out'); LEAD.grip(f, s, 'cup')
HOLD = lambda f, dz, tilt: (OL(0.0, -0.30, 1.30 + dz), tilt)
TPATH = [(3264, OL(0.0, -0.10, DZ + 0.0035), 0), (3280, OL(0.0, -0.36, 1.18), 65), (3296, OL(0.02, -0.38, 1.26), 72), (3304, OL(-0.03, -0.38, 1.22), 70),
         (3312, OL(0.03, -0.38, 1.27), 73), (3320, OL(-0.02, -0.38, 1.22), 69), (3330, OL(0.0, -0.37, 1.24), 70), (3370, OL(0.0, -0.37, 1.22), 70),
         (3392, OL(0.0, -0.10, DZ + 0.0035), 0)]
for f, p, tilt in TPATH:
    TAB.location = p; TAB.rotation_euler = (math.radians(tilt), 0, 0); TAB.keyframe_insert('location', frame=f); TAB.keyframe_insert('rotation_euler', frame=f)
for f, p, tilt in TPATH[1:-1]:
    sc.frame_set(f); Mt = TAB.matrix_world
    for s, sg in (('R', -1), ('L', 1)):
        LEAD.hand(s, f, Mt @ V((sg * 0.098, -0.02, -0.012)), Mt.to_3x3() @ V((0, 1, 0)), Mt.to_3x3() @ V((-sg, 0, 0)), 1.0, 'out'); LEAD.grip(f, s, 'cup')
palms_desk(3400)
for f in (3436, 3460):
    LEAD.handL('R', f, (0.20, -0.04, 1.30), (0.1, 0.9, 0.3), (-1, 0, 0), 1.0, 'low'); LEAD.grip(f, 'R', 'flat')
LEAD.handL('L', 3436, (0.08, 0.25, 0.86), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); LEAD.grip(3436, 'L', 'relaxed')
arms_down(LEAD, 3490); arms_down(LEAD, 3529)
LEAD.body(3264, 18, 10, 0, 0); LEAD.body(3290, 2, -6, 0, 0); LEAD.body(3300, 2, -4, 8, 3); LEAD.body(3310, 2, -4, -8, -3); LEAD.body(3322, 2, -4, 6, 2)
LEAD.body(3340, 0, -2, -6, 0); LEAD.body(3360, 0, -4, 8, 0); LEAD.body(3380, 0, -2, -8, 0); LEAD.body(3440, -2, -8, 0, 0); LEAD.body(3482, 4, -12, 0, 3); LEAD.body(3529, 2, -4, 0, 0)
fseq(LEAD, 3241, 3529, 'angry', 14); LEAD.fb(3264, 'angry_peak', 4); LEAD.fb(3353, 'shout', 4); LEAD.fb(3482, 'stubborn_peak', 5)
for f in (3390, 3410):     # EMP's hand slides under the desk to a button (desk underside)
    EMP.handL('L', f, (0.30, 0.25, DZ - 0.10), (1, 0, 0), (0, 0, 1), 1.0, 'out'); EMP.grip(f, 'L', 'relaxed')
EMP.handL('L', 3500, (0.32, 0.25, DZ - 0.07), (1, 0, 0), (0, 0, 1), 1.0, 'out'); EMP.grip(3500, 'L', 'point')
EMP.handL('L', 3506, (0.32, 0.25, DZ - 0.045), (1, 0, 0), (0, 0, 1), 1.0, 'out'); EMP.grip(3506, 'L', 'point')
emp_rest(3530)
EMP.body(3240, 2, 0, 0, 0); EMP.body(3270, -10, -6, 0, 0); EMP.body(3500, 6, 4, 0, 0)
EOF_MARK = 1
# S14: guards stride in, G1 scans his face (NOT RECOGNIZED f3800), G1 points to the pad
cast.set_look(G1[3], **cast.LOOKS['guard']); cast.set_look(G2[3], **cast.LOOKS['guard'])
for g, p0, p1, yaw in ((GD1, (-6.0, -0.30), (-1.55, -0.72), -5), (GD2, (-6.4, -0.55), (-1.95, -1.55), 10)):
    g.stance(3548, OO.x + p0[0], OO.y + p0[1], 0.0, yaw); g.walk(3548, 3652, (OO.x + p0[0], OO.y + p0[1]), (OO.x + p1[0], OO.y + p1[1])); g.walk_cycle(3548, 3652, 'stride', 2.4)
    arms_swing(g, 3548, 3652, 2.4, 0.15)
    g.stance(3653, OO.x + p1[0], OO.y + p1[1], 0.0, yaw); g.legs(3653, 'stand'); arms_down(g, 3653)
    g.body(3548, 4, 0, 0, 0); head_drift(g, 3560, 5634, (0, 0, 0, 0), (2, 4, 2), 30, int(p0[0] * -10), lean=2)
    g.fb(3548, 'stern' if 'stern' in CH.EXPR else 'cold', 4)
LEAD.stance(3530, OO.x + 0.0, OO.y - 0.80, 0.0, 90); LEAD.stance(3600, OO.x + 0.05, OO.y - 0.80, 0.0, 180)
arms_down(LEAD, 3600)
# G1 raises the scanner toward LEAD's face (f3661-3850), then points to the pad (f3875)
def g1_scan(f, tgt, lift=1.0):
    sc.frame_set(f); hp = GD1.W(f, 0.30, -0.24, 1.32)
    d = (tgt - hp).normalized(); GD1.hand('R', f, hp + d * 0.10 * lift, V((0, 0, 1)) - d * 0.2, -d, 1.0, 'out'); GD1.grip(f, 'R', 'fist')
DEFER.append(lambda: [g1_scan(f, EYES(LEAD, 3700)) for f in (3661, 3680, 3700, 3760, 3850)])
for f in (3866, 3900):
    GD1.handL('L', f, (0.45, 0.10, 1.35), (0.6, -0.8, 0.0), (0, 0, -1), 1.0, 'out'); GD1.grip(f, 'L', 'point')
def _d_scan():
    SCAN.location = (0, 0, -100); SCAN.keyframe_insert('location', frame=1)
    sc.frame_set(3661); vl.update()
    MhS = GD1.rig.matrix_world @ GD1.rig.pose.bones[P_ + 'RightHand'].matrix
    SCAN.matrix_world = MhS @ Matrix.Translation(V((0.0, 0.07, -0.025))) @ Euler((math.radians(-90), 0, 0)).to_matrix().to_4x4()
    SCAN.keyframe_insert('location', frame=3660); SCAN.keyframe_insert('rotation_euler', frame=3660)
    follow(SCAN, GD1.rig, 'RightHand', 3661, 5300, step=2)
    show_ranges(SCAN, [(3661, 5300)]); [show_ranges(c, [(3661, 5300)]) for c in SCAN.children]
DEFER_LATE = [_d_scan]
LEAD.body(3530, 6, 0, 0, 0); LEAD.body(3616, 0, -2, 14, 0); LEAD.body(3640, -4, 0, -10, 3); LEAD.body(3700, -2, -2, 0, 0); LEAD.body(3760, -2, 2, 4, -2); LEAD.body(3800, -6, -4, 0, 0)
fseq(LEAD, 3530, 3905, 'fear', 15); LEAD.fb(3640, 'flinch', 4); LEAD.fb(3740, 'squint', 5); LEAD.fb(3800, 'surprise_peak', 4); LEAD.fb(3860, 'horror', 5)
# S15: steps to the pad by the elevator and presses his right thumb (f3950), INVALID f4045
PADP = OL(PADX, Y0o + 0.055, 1.25)
LEAD.stance(3878, OO.x + 0.05, OO.y - 0.80, 0.0, -110); LEAD.walk(3878, 3946, (OO.x + 0.05, OO.y - 0.80), (OO.x + PADX + 0.05, OO.y - 2.36)); LEAD.walk_cycle(3878, 3946, 'walk', 2.1)
arms_swing(LEAD, 3878, 3940, 2.1)
LEAD.stance(3947, OO.x + PADX + 0.05, OO.y - 2.36, 0.0, -90); LEAD.legs(3947, 'stand')
for f in (3950, 3990, 4040, 4070, 4100):
    push = 0.004 if f in (4070,) else 0.0
    LEAD.hand('R', f, PADP + V((0.035, 0.035 - push, -0.055)), V((0.1, -0.3, 1)), V((-0.7, -0.7, 0)), 1.0, 'out'); LEAD.grip(f, 'R', 'thumbpress')
arms_down(LEAD, 3950); LEAD.handL('R', 3944, (0.30, -0.22, 1.15), (0.3, 0, 1), (0, 1, 0), 1.0, 'out')
PR.set_state(PADS, 1, 0); PR.set_state(PADS, 4045, 1); PR.set_state(PADS, 4140, 0)
LEAD.body(3947, 6, 6, 0, 0); LEAD.body(4045, 2, -2, 0, 0); LEAD.body(4090, 8, 4, 6, 2); LEAD.body(4120, 4, 0, -6, 0)
fseq(LEAD, 3906, 4140, 'fear', 15); LEAD.fb(4045, 'annoyed_s', 4); LEAD.fb(4070, 'angry_s', 5); LEAD.fb(4100, 'surprise_peak', 5)
GD1.stance(3906, OO.x - 1.00, OO.y - 1.25, 0.0, -60); GD1.legs(3906, 'stand'); arms_down(GD1, 3906); GD1.handL('R', 3906, (0.30, -0.24, 1.10), (0.3, 0, 1), (0, 1, 0), 1.0, 'out')   # v202: off LEAD's path to the pad (his cap cut into LEAD's head f3913)
GD2.stance(3906, OO.x - 1.55, OO.y - 0.95, 0.0, -20)
# v202: back on their v201 marks at the cut to the pad close-up (f3951), so later shots are unchanged
GD1.stance(3950, OO.x - 1.00, OO.y - 1.25, 0.0, -60); GD1.stance(3951, OO.x - 0.30, OO.y - 1.30, 0.0, -60)
GD2.stance(3950, OO.x - 1.55, OO.y - 0.95, 0.0, -20); GD2.stance(3951, OO.x - 1.20, OO.y - 1.10, 0.0, -20); GD2.legs(3906, 'stand'); arms_down(GD2, 3906)
# S16: POV cascade (he turns to the office, +Y). Phone -> licence -> passport, one object at a time
LEAD.stance(4141, OO.x + PADX + 0.10, OO.y - 2.25, 0.0, 80); LEAD.legs(4141, 'stand')
GD1.stance(4141, OO.x + PADX + 0.70, OO.y - 1.35, 0.0, -125); GD1.legs(4141, 'stand')
def held(act, side, f, lc, face_dir, up_dir, grip='flat'):
    """hand holding an object in front of the face: palm faces the face (object between palm and eyes)"""
    pc = act.W(f, *lc); eye = EYES(act, f)
    pn = (eye - pc).normalized(); fing = V(up_dir) - pn * V(up_dir).dot(pn)
    act.hand(side, f, pc, fing, pn, 1.0, 'low'); act.grip(f, side, grip); return pc, pn, fing.normalized()
LEAD.handL('L', 4141, (0.08, 0.25, 0.86), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); LEAD.grip(4141, 'L', 'relaxed')
LEAD.handL('R', 4170, (0.10, -0.24, 0.90), (0.2, -0.05, -1), (0, 1, 0), 1.0, 'back'); LEAD.grip(4170, 'R', 'relaxed')
DEFER.append(lambda: [held(LEAD, 'R', f, (0.30, -0.05, 1.38), None, (0, 0, 1), 'phone') for f in (4186, 4230, 4300, 4325)])
LEAD.handL('R', 4345, (0.10, -0.24, 0.90), (0.2, -0.05, -1), (0, 1, 0), 1.0, 'back'); LEAD.grip(4345, 'R', 'relaxed')
DEFER.append(lambda: [held(LEAD, 'R', f, (0.28, -0.04, 1.36), None, (0, 0.4, 1), 'pinch') for f in (4362, 4400, 4470)])
LEAD.handL('R', 4488, (0.10, -0.24, 0.90), (0.2, -0.05, -1), (0, 1, 0), 1.0, 'back'); LEAD.grip(4488, 'R', 'relaxed')
def _d_pass_hands():
    for f in (4500, 4540, 4600):
        for s, sg in (('R', -1), ('L', 1)):
            pc = LEAD.W(f, 0.30, sg * 0.11, 1.30); eye = EYES(LEAD, f); pn = (eye - pc).normalized()
            LEAD.hand(s, f, pc, V((0, 0, 1)) - pn * pn.z, LEAD.WD(f, (0, -sg, 0)), 1.0, 'low'); LEAD.grip(f, s, 'cup')
DEFER.append(_d_pass_hands)
arms_down(LEAD, 4618); arms_down(LEAD, 4660)
# attach each object to the right hand (rigid follow from its pose at the first frame)
def attach_follow(o, act, side, f0, f1, place_fn):
    sc.frame_set(f0); vl.update(); place_fn(o, f0)
    o.keyframe_insert('location', frame=f0 - 1); o.keyframe_insert('rotation_euler', frame=f0 - 1)
    follow(o, act.rig, ('Right' if side == 'R' else 'Left') + 'Hand', f0, f1, step=1)
def place_screenwise(o, f, act=LEAD, side='R', back=0.03, along=0.03):
    Mh = act.rig.matrix_world @ act.rig.pose.bones[P_ + ('RightHand' if side == 'R' else 'LeftHand')].matrix
    pc = Mh @ V((0, 0.07, 0)); eye = EYES(act, f); pn = (eye - pc).normalized()
    fing = (Mh.to_3x3() @ V((0, 1, 0))).normalized(); fing = (fing - fing.dot(pn) * pn).normalized()
    X = fing.cross(pn); M = Matrix((X, fing, pn)).transposed()
    o.matrix_world = Matrix.Translation(pc + pn * back + fing * along) @ M.to_4x4()
PH_L.animation_data_clear()
PH_L.location = LOC(OO, -0.42, -0.18, DZ + 0.0041); PH_L.rotation_euler = (0, 0, math.radians(-8))
for ff in (316, 703): PH_L.keyframe_insert('location', frame=ff); PH_L.keyframe_insert('rotation_euler', frame=ff)
def place_toward(o, f, act, side, tgt_act, back=0.03, along=0.03):
    Mh = act.rig.matrix_world @ act.rig.pose.bones[P_ + ('RightHand' if side == 'R' else 'LeftHand')].matrix
    pc = Mh @ V((0, 0.07, 0)); pn = (EYES(tgt_act, f) - pc).normalized()
    fing = (Mh.to_3x3() @ V((0, 1, 0))).normalized(); fing = (fing - fing.dot(pn) * pn).normalized()
    X = fing.cross(pn); o.matrix_world = Matrix.Translation(pc + pn * back + fing * along) @ Matrix((X, fing, pn)).transposed().to_4x4()
DEFER_LATE.append(lambda: attach_follow(PH_F, EMP, 'R', 1025, 1250, lambda o, f: place_toward(o, f, EMP, 'R', LEAD)))
show_ranges(PH_F, [(1025, 1250)]); [show_ranges(c, [(1025, 1250)]) for c in PH_F.children]
show_ranges(PH_S, [(9000, 9001)]); [show_ranges(c, [(9000, 9001)]) for c in PH_S.children]
DEFER_LATE.append(lambda: attach_follow(PH_L, LEAD, 'R', 1240, 1345, place_screenwise))
DEFER_LATE.append(lambda: attach_follow(PH_L, LEAD, 'R', 4186, 4330, place_screenwise))
show_ranges(PH_L, [(317, 703), (1240, 1345), (4186, 4330)]); [show_ranges(c, [(317, 703), (1240, 1345), (4186, 4330)]) for c in PH_L.children]
PR.set_state(PH_LS, 1240, 1); PR.set_state(PH_LS, 1258, 2); PR.set_state(PH_LS, 1268, 3); PR.set_state(PH_LS, 1278, 4); PR.set_state(PH_LS, 1288, 5); PR.set_state(PH_LS, 1296, 6)
PR.set_state(PH_LS, 4186, 7); PR.set_state(PH_LS, 4295, 8)
DEFER_LATE.append(lambda: attach_follow(CARD, LEAD, 'R', 4362, 4486, lambda o, f: place_screenwise(o, f, back=0.012, along=0.085)))
show_ranges(CARD, [(4362, 4486)]); [show_ranges(c, [(4362, 4486)]) for c in CARD.children]
PR.set_state(CARDF, 1, 0); PR.set_state(CARDF, 4440, 1)
def place_passport(o, f):
    pr = HAND(LEAD, 'R', f); pl = HAND(LEAD, 'L', f); c = (pr + pl) / 2; eye = EYES(LEAD, f); pn = (eye - c).normalized()
    X = (pl - pr); X = (X - X.dot(pn) * pn).normalized(); Y = pn.cross(X)
    o.matrix_world = Matrix.Translation(c + pn * 0.02) @ Matrix((X, Y, pn)).transposed().to_4x4()
DEFER_LATE.append(lambda: attach_follow(PASS, LEAD, 'R', 4500, 4616, place_passport))
for h_ in PASSH: pass
show_ranges(PASS, [(4500, 4616)]); [show_ranges(c, [(4500, 4616)]) for c in PASS.children]
# passport opens f4531-4560 (halves rotate from closed to flat) -> page visible from f4555
for h_, sg in zip(PASSH, (1, -1)):
    h_.rotation_euler = (0, math.radians(sg * 6), 0); h_.keyframe_insert('rotation_euler', frame=4500); h_.keyframe_insert('rotation_euler', frame=4531)   # already open on the photo page (the opening showed the covers' upside-down text)
    h_.rotation_euler = (0, math.radians(sg * 6), 0); h_.keyframe_insert('rotation_euler', frame=4556)   # halves dip AWAY from his eye: the inner page shows (a V toward him hid it behind the covers' reversed text)
PASSP.location.z = 0.005; key_hide(PASSP, 4499, True); key_hide(PASSP, 4500, False)
# G1's gloved hand + scanner beam over the licence (f4400-4450)
DEFER.append(lambda: [g1_scan(f, HAND(LEAD, 'R', f) + LEAD.WD(f, (0, 0, 0.08))) for f in (4380, 4405, 4450)])
LEAD.body(4141, 8, 4, 0, 0); LEAD.body(4186, 12, 22, 0, 0); LEAD.body(4330, 10, 16, 0, 0); LEAD.body(4362, 10, 18, 0, 0); LEAD.body(4500, 10, 18, 0, 0); LEAD.body(4618, 2, 0, 10, 0); LEAD.body(4640, 0, 0, -28, 0)
fseq(LEAD, 4141, 4660, 'fear', 14); LEAD.fb(4150, 'panic', 4); LEAD.fb(4295, 'despair', 5); LEAD.fb(4440, 'horror', 5); LEAD.fb(4600, 'surprise_peak', 5); LEAD.fb(4625, 'regret_peak', 5)
# S17: the elevator: indicator, doors open (4706-4745), the DOUBLE walks out, buttons his jacket, rack to his face f4889
DL, DR = OFF['doorL'], OFF['doorR']; CABL = OFF['cablight']
for d_, sg in ((DL, -1), (DR, 1)):
    x0 = d_.location.x
    for f, dx in ((1, 0), (4706, 0), (4745, sg * 0.60), (5340, sg * 0.60), (5380, 0)):
        d_.location.x = x0 + dx; d_.keyframe_insert('location', frame=f)
for f, e in ((1, 0), (4634, 0), (4638, 120), (5380, 120), (5390, 0)):
    CABL.data.energy = e; CABL.data.keyframe_insert('energy', frame=f)
LEAD.stance(4631, OO.x + 0.55, OO.y - 1.70, 0.0, 200); LEAD.legs(4631, 'stand'); arms_down(LEAD, 4631)
EXw = OO.x + EXo
DBL.stance(4661, EXw, OO.y + Y0o - 1.1, 0.0, 90); DBL.legs(4661, 'stand')
DBL.walk(4751, 4830, (EXw, OO.y + Y0o - 1.1), (EXw + 0.05, OO.y - 2.25)); DBL.walk_cycle(4751, 4830, 'walk', 1.6)
DBL.stance(4751, EXw, OO.y + Y0o - 1.1, 0.0, 90)
DBL.stance(4831, EXw + 0.05, OO.y - 2.25, 0.0, 30)
DBL.walk(4840, 4990, (EXw + 0.05, OO.y - 2.25), (OO.x + PADX - 0.02, OO.y - 2.42)); DBL.walk_cycle(4840, 4990, 'walk', 1.5)
DBL.stance(4840, EXw + 0.05, OO.y - 2.25, 0.0, 0)
DBL.stance(4991, OO.x + PADX - 0.02, OO.y - 2.42, 0.0, -90); DBL.legs(4991, 'stand')
arms_down(DBL, 4661); arms_down(DBL, 4795)
for f in (4806, 4820, 4834, 4846):      # buttoning the jacket (both hands pinch at the waist button)
    DBL.handL('R', f, (0.19, -0.075, 1.04), (0.3, 0.8, 0.2), (-1, 0, 0), 1.0, 'low'); DBL.grip(f, 'R', 'pinch')
    DBL.handL('L', f, (0.19, 0.085, 1.07), (0.3, -0.8, 0.2), (-1, 0, 0), 1.0, 'low'); DBL.grip(f, 'L', 'pinch')
arms_down(DBL, 4860)
DBL.body(4661, 2, -6, 0, 0); DBL.body(4800, 6, 14, 0, 0); DBL.body(4850, 0, -2, 0, 0); DBL.body(4880, 0, -6, 12, 0); DBL.body(4910, 0, -4, 18, 0)
fseq(DBL, 4661, 5955, 'cold', 18, seed=3)
DBL.fb(4889, 'cold_smile', 6); DBL.blink(4900, 5010, 5140, 5300, 5470, 5640, 5760, 5890)
LEAD.body(4661, 0, 0, -10, 0); LEAD.body(4720, -4, -2, -6, 0); LEAD.body(4889, -8, -6, 0, 2)
fseq(LEAD, 4661, 4910, 'fear', 15); LEAD.fb(4725, 'eyeswide', 5); LEAD.fb(4889, 'jawdrop', 5)
# S18: same voice (waveform), same prints (index tap f5000, green pad), same name (EMP monitor), scanner -> VERIFIED f5262
for f in (4996, 5000, 5010, 5030):
    DBL.hand('R', f, PADP + V((0.0, 0.06 + (0.0 if f in (5000, 5010) else 0.05), -0.02)), V((0, -0.6, 0.8)), V((0.0, -0.6, -0.8)).cross(V((1, 0, 0))), 1.0, 'out'); DBL.grip(f, 'R', 'point')
arms_down(DBL, 5045)
PR.set_state(PADS, 5000, 2); PR.set_state(PADS, 5120, 0)
DBL.stance(5046, OO.x + PADX - 0.02, OO.y - 2.42, 0.0, 120)
DBL.body(4955, 2, 2, 20, 0); DBL.body(4996, 6, 10, 0, 0); DBL.body(5060, 0, -4, 0, 0); DBL.body(5200, 0, -6, -6, 0); DBL.body(5262, 4, 6, 0, 0); DBL.body(5280, 0, -4, 0, 0)
for f, n in ((4955, 'vis_O' if False else 'calm'), (4963, 'cold_smile'), (5262, 'cold_smile')): DBL.fb(f, n, 5)
for f in range(4955, 4995, 8): DBL.fb(f, ['calm', 'cold_smile'][(f // 8) % 2], 3)
LEAD.stance(4911, OO.x + 0.55, OO.y - 1.70, 0.0, 210)
LEAD.body(4911, -6, -4, 0, 0); LEAD.body(5000, -2, 2, -20, 0); LEAD.body(5041, -2, 0, 24, 2); LEAD.body(5060, -2, 0, -24, -2); LEAD.body(5080, -2, 2, 10, 0); LEAD.body(5300, 6, 6, 0, 0)
fseq(LEAD, 4911, 5340, 'fear', 14); LEAD.fb(4915, 'jawdrop', 5); LEAD.fb(5041, 'annoyed_s', 5); LEAD.fb(5070, 'sad_peak', 5); LEAD.fb(5262, 'despair', 5); LEAD.fb(5300, 'angry_peak', 5)
GD1.stance(4911, OO.x - 0.30, OO.y - 1.05, 0.0, -40); GD1.legs(4911, 'stand')
DEFER.append(lambda: [g1_scan(f, EYES(DBL, 5180)) for f in (5140, 5170, 5240, 5290)])
GD2.stance(4911, OO.x + 0.30, OO.y - 0.90, 0.0, -100); GD2.legs(4911, 'stand')
# S19: guards escort LEAD backward to the glass door (hands on his upper arms from behind), his right arm reaches out
def _d_guard(g, sideoff, side):
    oside = 'L' if side == 'R' else 'R'
    for f in range(5320, 5634, 10):
        sc.frame_set(f)
        if sideoff > 0:      # G2: cups LEAD's left upper arm from behind
            arm = BONE(LEAD, 'LeftArm', f, (0, 0.12, 0)); out = V((0, 0.07, 0)) + V((-0.03, 0, 0))
            g.hand(oside, f, arm + out, V((0.1, -1, -0.5)), V((0.2, -1, 0)), 1.0, 'out'); g.grip(f, oside, 'cup')
        else:                # G1: flat palm on his right shoulder blade (his right arm stays free to reach)
            g.hand(side, f, LEAD.W(f, -0.16, -0.12, 1.34), LEAD.WD(f, (0, 0.2, 1)), LEAD.WD(f, (1, 0, 0)), 1.0, 'out'); g.grip(f, side, 'flat')
D0 = V((OO.x + 0.55, OO.y - 1.70)); D1 = V((OO.x - 6.35, OO.y - 0.30))
LEAD.stance(5320, D0.x, D0.y, 0.0, 330 - 360)
LEAD.walk(5345, 5600, (D0.x, D0.y), (D1.x, D1.y)); LEAD.walk_cycle(5345, 5600, 'back', 1.8)
LEAD.stance(5345, D0.x, D0.y, 0.0, -10); LEAD.stance(5601, D1.x, D1.y, 0.0, -10); LEAD.legs(5601, 'stand')
for f in range(5345, 5634, 12):
    LEAD.handL('R', f, (0.30 + 0.03 * math.sin(f * 0.2), -0.20, 1.15 + 0.03 * math.sin(f * 0.13)), (0.8, 0.1, 0.4), (0, 0.3, -1), 1.0, 'low'); LEAD.grip(f, 'R', 'flat')   # bent pleading reach (the straight arm read as flung)
    LEAD.handL('L', f, (0.10, 0.22, 0.90), (0.25, 0.05, -1), (0, -1, 0), 1.0, 'low'); LEAD.grip(f, 'L', 'relaxed')
LEAD.body(5345, -8, -6, 0, 0); LEAD.body(5400, -10, -8, 6, 3); LEAD.body(5488, -12, -14, 0, 0); LEAD.body(5540, -10, -8, -6, -3); LEAD.body(5600, -8, -6, 0, 0)
fseq(LEAD, 5341, 5634, 'sad', 14); LEAD.fb(5376, 'angry_peak', 5); LEAD.fb(5488, 'scream', 5); LEAD.fb(5520, 'despair', 6); LEAD.fb(5544, 'scream', 5); LEAD.fb(5590, 'despair', 6)
for g, sideoff, side in ((GD1, -1, 'L'), (GD2, 1, 'L')):
    g.stance(5320, D0.x - 0.05, D0.y + sideoff * 0.55, 0.0, -10)
    g.walk(5345, 5600, (D0.x - 0.55, D0.y + sideoff * 0.52), (D1.x - 0.55, D1.y + sideoff * 0.52)); g.walk_cycle(5345, 5600, 'walk', 1.8)
    g.stance(5345, D0.x - 0.55, D0.y + sideoff * 0.52, 0.0, -10); g.stance(5601, D1.x - 0.55, D1.y + sideoff * 0.52, 0.0, -10); g.legs(5601, 'stand')
    DEFER.append(lambda g=g, sideoff=sideoff, side=side: _d_guard(g, sideoff, side))
    g.body(5345, 8, 2, 0, 0)
DBL.stance(5341, OO.x + PADX - 0.3, OO.y - 2.2, 0.0, 160); DBL.legs(5341, 'stand'); arms_down(DBL, 5341)
# S20: the DOUBLE watches him leave, sits in the visitor chair, EMP (standing) slides a new tablet, he signs (fingertip)
DBL.stance(5635, OO.x - 4.8, OO.y - 0.30, 0.0, 180); DBL.legs(5635, 'stand'); arms_down(DBL, 5635)
# he stands IN FRONT of the chair, then steps back and sits (standing at the seat position put his shins inside the chair)
DBL.stance(5726, OO.x + 0.0, OO.y - 0.56, 0.0, 90); DBL.legs(5726, 'stand'); DBL.legs(5736, 'stand')
DBL.walk(5734, 5758, (OO.x + 0.0, OO.y - 0.56), (OO.x + 0.0, OO.y - 0.92)); DBL.legs(5760, 'sit')
for f in (5770, 5830):
    for s, sg in (('R', -1), ('L', 1)):
        DBL.handL(s, f, (0.50, sg * 0.22, DZ + 0.015), (1, -sg * 0.15, -0.1), (0, 0, -1), 1.0, 'out'); DBL.grip(f, s, 'relaxed')
tab_key(5776, TAB_DESK + V((0.05, 0.25, 0)), 0); tab_key(5778, TAB_DESK + V((0.05, 0.25, 0)), 0); tab_key(5818, TAB_DESK + V((0, -0.10, 0)), 0)
PR.set_state(TABS, 5776, 1); PR.set_state(TABS, 5940, 7)
for k, f in enumerate(range(5836, 5925, 8)):
    sc.frame_set(f); TS = TAB.matrix_world @ V((-0.05 + 0.011 * k, -0.06 + 0.006 * math.sin(k * 1.9), 0.006))
    DBL.hand('R', f, TS + V((-0.035, -0.06, 0.035)), V((0.25, 0.75, -0.6)), V((0, -0.3, -1)), 1.0, 'out'); DBL.grip(f, 'R', 'point')
DBL.handL('R', 5932, (0.50, -0.22, DZ + 0.015), (1, 0.15, -0.1), (0, 0, -1), 1.0, 'out'); DBL.grip(5932, 'R', 'relaxed')
DBL.body(5635, 0, 0, -8, 0); DBL.body(5699, 0, -2, 30, 0); DBL.body(5770, 14, 10, 0, 0); DBL.body(5840, 22, 22, 0, 0); DBL.body(5900, 10, 4, 0, 0); DBL.body(5955, 8, 0, -6, 0)
DBL.fb(5669, 'cold', 5); DBL.fb(5690, 'cold_blink', 5); DBL.fb(5900, 'grin', 6); DBL.fb(5925, 'happy_peak', 5)
EMP.stance(5635, OO.x + 0.45, OO.y + 0.70, 0.0, -100); EMP.legs(5635, 'stand'); arms_down(EMP, 5635)
for f in (5778, 5798, 5818):
    sc.frame_set(f); TABc = TAB.matrix_world @ V((0.0, 0.125, 0.004))
    EMP.hand('R', f, TABc + V((0.02, 0.03, 0.012)), V((0, -1, -0.1)), V((0, 0, -1)), 1.0, 'out'); EMP.grip(f, 'R', 'flat')
arms_down(EMP, 5840); EMP.body(5635, 6, 2, 0, 0); EMP.body(5790, 30, 16, 0, 0); EMP.body(5840, 6, 2, 0, 0); fseq(EMP, 5635, 5955, 'calm', 22)
# S21: the booth again: the STRANGER (SupA, from behind) sits on the stool as the flashes start; holo face over him
cast.set_look(SUPA[3], frame=5956, **cast.LOOKS['stranger'])
EMP.stance(5956, BO.x - 0.10, BO.y, 0.0, 0); EMP.legs(5956, 'stool'); knees(EMP, 5956); knees(EMP, 6113)
EMP.body(5956, 3, -4, 6, 1); EMP.body(6040, 3, -8, -6, 0); EMP.body(6113, 3, -6, 2, 0)
for k, f in enumerate((6080, 6092, 6104, 6111)): key_flash(FLASH_EV[k % len(FLASH_EV)][1], f, 1.0 if k < 3 else 1.4)
# holo face mapping over the stranger (a lead holo head at his head, f6035-6113)
HS = A.place(HOLO_SRC, C_DEV, EYES(LEAD, 1) + V((-0.03, 0, -0.04)), (0, 0, 0), name='HoloStranger'); HS['holo'] = 0.0; HS.visible_shadow = False
for f, h, s in ((6030, 0.0, 1.06), (6040, 1.0, 1.03), (6113, 0.8, 1.01)):
    HS['holo'] = h; HS.scale = (s, s, s); HS.keyframe_insert('["holo"]', frame=f); HS.keyframe_insert('scale', frame=f)
show_ranges(HS, [(6030, 6113)])
LEAD.stance(5956, BO.x + 900, BO.y, -80, 0)
# ---------------- visibility: each actor only where it acts (rig meshes keyed; no hidden rigs evaluated)
RANGES = {'lead': [(1, 5634)], 'dbl': [(1816, 2154), (4661, 5955)], 'supa': [(317, 703), (1025, 1250), (1391, 1630), (2503, 3905), (5635, 5955), (5956, 6113)],
          'g1': [(3530, 5634)], 'g2': [(3530, 5634)]}
MESHES = {'lead': [o for o in MAIN.objects if o.type == 'MESH'], 'dbl': [o for o in C_DBL.objects if o.type == 'MESH'],
          'supa': [o for o in SUPA[3] if o.type == 'MESH'], 'g1': [o for o in G1[3] if o.type == 'MESH'], 'g2': [o for o in G2[3] if o.type == 'MESH']}
for k, rr_ in RANGES.items():
    for o in MESHES[k]: show_ranges(o, rr_)
# ---------------- bake all actors
# v202 director fixes: milder faces where stacked shape keys broke the face (moustache tip f2209-2241, crushed brows f3165,
# eyelid crescent in the eye macro f3773). Expression keys and blinks in these ranges are replaced; elsewhere unchanged.
FACE_FIX = {(2196, 2252): [(2198, 'eyeswide'), (2216, 'flinch'), (2234, 'eyeswide'), (2250, 'flinch')],
            (3150, 3186): [(3152, 'regret_s'), (3170, 'calm'), (3184, 'regret_s')],
            (3745, 3798): [(3746, 'eyeswide'), (3768, 'eyeswide'), (3790, 'flinch')]}
for (a_, b_), keys_ in FACE_FIX.items():
    LEAD.FACE[:] = [k_ for k_ in LEAD.FACE if not a_ <= k_[0] <= b_]
    LEAD.BL[:] = [k_ for k_ in LEAD.BL if not a_ - 6 <= k_ <= b_ + 6]
    for f_, n_ in keys_: LEAD.fb(f_, n_, 6)
for a in ACT.values(): a.finalize()
import seatfit
SEATS = [(LEAD, 100, [OB['Stool']], {1}, True), (EMP, 6060, [OB['Stool']], {5956}, False),
         (LEAD, 400, [OB['VisitorChair']], {317}, True), (DBL, 5800, [OB['VisitorChair']], {5726}, False),
         (EMP, 400, [OB['EmpChair']], {317}, True), (EMP, 2600, [OB['EmpChair']], {2503}, False),
         (LEAD, 1700, [OB['Apt_sofa_02']], {1631}, True)]
cafe = [o for o in C_ST.objects if o.name.startswith('Cafe_chair')]
cafe.sort(key=lambda o: o.matrix_world.translation.y)
if len(cafe) >= 2: SEATS += [(LEAD, 1100, [cafe[0]], {1025}, True), (EMP, 1100, [cafe[1]], {1025}, True)]
SEAT_REPORT = []; SEAT_POSE = []        # (seat root, first frame of the shot, loc, rot, scale): each shot keeps its own fit
GASLIFT = ('VisitorChair', 'EmpChair')
for act, f, objs, sfs, turn in SEATS:
    try:
        for o in objs:
            if o.animation_data: o.animation_data_clear()
        SEAT_REPORT.append(seatfit.fit(act, f, objs, sfs, turn=turn)); act.finalize()
        if objs[0].name in GASLIFT: SEAT_REPORT.append(seatfit.lower_gaslift(act, f, objs, sfs, turn)); act.finalize()
        SEAT_REPORT.append(seatfit.feet_fit(act, f, objs, sfs)); act.finalize()
        ks = sorted(seatfit.seated_keys(act, sfs)); smp = sorted({f, min(ks) + 4, max(ks) - 2} if ks else {f})
        SEAT_REPORT.append(seatfit.clear(act, f, objs, smp))
        SEAT_POSE.append((objs[0], min(sfs), objs[0].location.copy(), objs[0].rotation_euler.copy(), objs[0].scale.copy()))
    except Exception as e:
        import traceback; traceback.print_exc(); SEAT_REPORT.append(f'SEATFIT FAIL {act.name} f{f} {e}')
for o, f0, loc, rot, scl in SEAT_POSE:
    if o.animation_data: o.animation_data_clear()
for o, f0, loc, rot, scl in SEAT_POSE:
    o.location, o.rotation_euler, o.scale = loc, rot, scl
    for dp in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(dp, frame=f0)
for o in {p_[0] for p_ in SEAT_POSE}:
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    SEAT_REPORT.append(f'SEATKEYS {o.name} ' + ' '.join(str(p_[1]) for p_ in SEAT_POSE if p_[0] is o))
# the double stands in front of the visitor chair (5726-5745): the chair waits 30 cm back and rolls under him as he sits
VCH_ = OB['VisitorChair']; sc.frame_set(5800); vl.update(); seated_loc = VCH_.location.copy()
fwdD = DBL.WD(5800, (1, 0, 0)); fwdD.z = 0; fwdD.normalize(); back_loc = seated_loc - fwdD * 0.30
# S11-S19 (2503-5725): the lead STANDS where he sat in S2, so the chair is rolled aside (it stood inside his legs)
sc.frame_set(400); vl.update(); park_loc = VCH_.location.copy() + V((1.15, -0.55, 0))
VCH_.location = park_loc; VCH_.keyframe_insert('location', frame=2503)
for f_, l_ in ((5726, back_loc), (5746, back_loc), (5758, seated_loc)):
    VCH_.location = l_; VCH_.keyframe_insert('location', frame=f_)
for fc in iter_fcurves(VCH_.animation_data.action):
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if int(kp.co.x) == 5746 else 'CONSTANT'
for l_ in SEAT_REPORT: print(l_)
for fn in DEFER: fn()
for fn in DEFER_LATE: fn()
capm = mat_basic('GuardCap', '#141B2E', rough=0.6); lensm = mat_basic('GuardShades', '#050505', rough=0.08, metal=0.3)
for g in (GD1, GD2):
    f0 = 3653; sc.frame_set(f0); vl.update()
    Mh = g.rig.matrix_world @ g.rig.pose.bones[P_ + 'Head'].matrix; e = Mh @ EYE_REL; fwd = g.WD(f0, (1, 0, 0)); yaw = math.atan2(fwd.y, fwd.x)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.105, depth=0.09); cap = bpy.context.active_object; cap.name = g.name + '_Cap'; link_to(cap, C_CH)
    cap.data.materials.append(capm); bevel_all(cap, 0.02, 3)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.12, depth=0.008); br = bpy.context.active_object; br.name = g.name + '_Brim'; link_to(br, C_CH)
    br.data.materials.append(capm); br.parent = cap; br.location = (0.06, 0, -0.042); br.scale = (0.85, 0.75, 1)
    cap.location = e + fwd * -0.015 + V((0, 0, 0.115)); cap.rotation_euler = (0, 0, yaw)
    gl_ = A.place(A.ph('round_spectacles', size=0.14), C_CH, e + fwd * 0.075 + V((0, 0, -0.01)), (0, 0, math.degrees(yaw) + 90), name=g.name + '_Shades')
    for o_ in (cap, gl_):
        child_of(o_, g.rig, 'Head', f0)
        show_ranges(o_, [(3530, 5634)])
    for s_ in gl_.material_slots: s_.material = lensm
fw = bpy.data.materials.get('Sup_Footwear')
if fw:
    Pf = fw.node_tree.nodes['Principled BSDF']; src = Pf.inputs['Base Color'].links[0].from_socket
    mx_ = fw.node_tree.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'; mx_.inputs['Factor'].default_value = 1.0
    fw.node_tree.links.new(src, mx_.inputs[6]); mx_.inputs[7].default_value = (0.08, 0.08, 0.09, 1); fw.node_tree.links.new(mx_.outputs[2], Pf.inputs['Base Color'])
print('PERF_DONE')
# =====================================================================================================================
# extra set dressing tied to the story: logo flight case in the booth, elevator floor indicator, EMP monitor swap
# =====================================================================================================================
CASE0 = OB.get('Case0'); LOGO = OB.get('BoothLogo')
if CASE0:
    CASE0.location = LOC(BO, -1.20, 0.50, 0.25); _dd = V((-0.65, 0.30)).normalized()   # inside the post ring (a truss post cut the logo)
    CASE0.rotation_euler = (0, 0, math.atan2(_dd.y, _dd.x) - math.radians(90))   # logo side faces INTO the booth (it faced the drapes)
    if LOGO: LOGO.parent = CASE0; LOGO.location = (0, -0.2775, 0.02); LOGO.rotation_euler = (math.radians(90), 0, 0)
ELI = PR._screen_plane('ElevatorFloor', 0.36, 0.12, 0.0, U('elev_atlas.png'), C_PROP, 3.0, 13)
ELI.location = OL(EXo, Y0o + 0.075, 2.62); ELI.rotation_euler = (math.radians(90), 0, math.radians(180))
PR.set_atlas(ELI, 1, 12, 13)
for k, f in enumerate(range(4640, 4704, 6)): PR.set_atlas(ELI, f, k, 13)
PR.set_atlas(ELI, 4704, 12, 13)
bpy.data.objects.remove(EMS, do_unlink=True)   # replaced by EMS2 (deleted, not hidden: see the apartment laptop)
EMS2 = PR.screen_multi('EmpMonitorAtlas', 0.54, 0.31, 0.0, [U('emp_monitor.png'), U('emp_name.png')], C_PROP, 2.5)
EMS2.location = OL(0.35, 0.335, DZ + 0.33); EMS2.rotation_euler = (math.radians(90), 0, math.radians(180))
PR.set_state(EMS2, 1, 0); PR.set_state(EMS2, 5094, 1)
EMS = EMS2
# v203 director audit: the verdicts show on a PHYSICAL scanner screen beside the elevator door, above the thumb pad
DOORS = PR.screen_multi('DoorScreen', 0.24, 0.072, 0.0, [U('door_idle.png'), U('door_notrecognized.png'), U('door_verified.png')], C_PROP, 2.6)
DOORS.location = OL(PADX, Y0o + 0.135, 1.62); DOORS.rotation_euler = (math.radians(90), 0, math.radians(180))   # in front of the wall slats
_db = OB.new('DoorScreenBezel', bpy.data.meshes.new('DoorScreenBezel')); C_PROP.objects.link(_db)
import bmesh as _bm; _b = _bm.new(); _bm.ops.create_cube(_b, size=1.0); _b.to_mesh(_db.data); _b.free()
_db.scale = (0.27, 0.03, 0.10); _db.location = OL(PADX, Y0o + 0.118, 1.62); _db.data.materials.append(mat_basic('DoorBezelM', '#0E0F12', rough=0.35, metal=0.4))
PR.set_state(DOORS, 1, 0); PR.set_state(DOORS, 3800, 1); PR.set_state(DOORS, 3906, 0); PR.set_state(DOORS, 5262, 2); PR.set_state(DOORS, 5341, 0)
DOORP = OL(PADX, Y0o + 0.135, 1.62)
# =====================================================================================================================
# camera framings S3–S7, S11–S21 (S1, S2, S8–S10 above)
# =====================================================================================================================
BB = ST['billboard']; BBW = lambda d: (lambda f, d=V(d): BB.matrix_world @ V((d.x, d.z, -d.y)) if False else BB.matrix_world.translation + V(d))
ck(704, BBW((2.3, -3.4, 0.6)), BBW((2.3, 0, 0.6)), 40, 8)   # v203: the whole billboard (an ECU of the painted face read as a distorted face)
ck(745, BBW((1.0, -11.0, -5.0)), BBW((0.5, 0, -2.0)), 28, 8)
ck(746, lambda f: LOC(SO, 2.2, 3.3, 1.5), lambda f: LEAD.W(f, 0, 0, 1.25), 30, 4)
ck(772, lambda f: LOC(SO, 2.0, 3.2, 0.95), lambda f: LEAD.W(f, 0, 0, 1.35), 30, 4)
ck(773, rel(eyes_of(LEAD), (0.72, -0.28, -0.28)), rel(eyes_of(LEAD), (0, 0, 0.0)), 55, 2.8)
ck(815, rel(eyes_of(LEAD), (0.60, -0.12, -0.32)), rel(eyes_of(LEAD), (0, 0, 0.03)), 58, 2.8)
ck(816, lambda f: LOC(SO, -1.2, -1.6, 0.45), lambda f: LOC(SO, 2.4, 6.4, 9.0), 16, 5.6)
ck(872, lambda f: LOC(SO, -1.0, -1.3, 0.55), lambda f: LOC(SO, 2.6, 6.4, 9.5), 16, 5.6)
ck(885, lambda f: LOC(SO, -1.3, 3.7, 0.6), lambda f: LOC(SO, 7.0, 7.0, 3.0), 20, 5.6)
ck(886, lambda f: LOC(SO, 9.55, 6.85, 1.62), lambda f: LOC(SO, 10.0, 8.1, 1.62), 40, 5.6)
ck(930, lambda f: LOC(SO, 9.65, 6.95, 1.64), lambda f: LOC(SO, 10.0, 8.1, 1.62), 44, 5.6)
ck(931, lambda f: LOC(SO, 10.12, 7.6, 1.60), rel(eyes_of(LEAD), (0, 0, -0.02)), 50, 2.8)
ck(975, lambda f: LOC(SO, 10.05, 7.5, 1.62), rel(eyes_of(LEAD), (0, 0, -0.02)), 55, 2.8)
ck(976, lambda f: LOC(SO, 10.35, 8.05, 1.50), lambda f: LOC(SO, 10.16, 7.0, 1.56), 30, 4)   # whole head in frame (it was cut at the left edge)
ck(1024, lambda f: LOC(SO, 10.75, 8.0, 1.52), lambda f: LOC(SO, 10.16, 7.0, 1.56), 30, 4)
ck(1025, lambda f: LEAD.W(f, 0.42, 0.06, 1.02), lambda f, g=obj_at(PH_F): g(f) + V((0, 0, 0.07)), 32, 2.8)   # friend holds his phone to the lens, whole head in frame (the tighter crop cut his face at the eyes)
ck(1070, lambda f: LEAD.W(f, 0.50, 0.03, 1.02), lambda f, g=obj_at(PH_F): g(f) + V((0, 0, 0.07)), 32, 2.8)
ck(1071, obj_at(PH_F, (0.0, 0.0, 0.24)), obj_at(PH_F), 45, 8)                                    # phone macro, assistant head
ck(1115, obj_at(PH_F, (0.01, 0.0, 0.19)), obj_at(PH_F), 48, 8)
ck(1116, rel(eyes_of(LEAD), (0.12, 0.70, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.04)), 55, 2.8)
ck(1160, rel(eyes_of(LEAD), (0.06, 0.52, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.04)), 58, 2.8)
ck(1161, lambda f: EMP.W(f, -0.55, 0.30, 1.35), rel(eyes_of(LEAD), (0, 0, -0.06)), 40, 2.8)
ck(1205, lambda f: EMP.W(f, -0.50, 0.20, 1.32), rel(eyes_of(LEAD), (0, 0, -0.06)), 42, 2.8)
ck(1206, rel(eyes_of(LEAD), (0.55, 0.30, -0.12)), rel(eyes_of(LEAD), (0, 0, -0.10)), 45, 2.8)
ck(1250, rel(eyes_of(LEAD), (0.50, 0.25, -0.10)), rel(eyes_of(LEAD), (0, 0, -0.12)), 48, 2.8)
ck(1251, rel(eyes_of(LEAD), (-0.16, -0.14, 0.07)), obj_at(PH_L), 45, 5.6)                      # OTS phone counter
ck(1295, rel(eyes_of(LEAD), (-0.12, -0.12, 0.05)), obj_at(PH_L), 48, 5.6)
ck(1296, rel(eyes_of(LEAD), (0.78, 0.22, -0.32)), rel(eyes_of(LEAD), (0, 0, 0.05)), 35, 2.8)
ck(1340, rel(eyes_of(LEAD), (0.70, 0.30, -0.30)), rel(eyes_of(LEAD), (0, 0, 0.08)), 35, 2.8)
for k, f in enumerate(range(1341, 1391, 10)):
    a_ = math.radians(36 * k + 20)
    ck(f, lambda f, a_=a_: LOC(SO, 24.0 + 1.45 * math.cos(a_), 5.0 + 1.45 * math.sin(a_), 1.5), lambda f: LOC(SO, 24.0, 5.0, 1.45), 28, 2.8)
ck(1391, lambda f: LEAD.W(f, 1.2, -1.7, 1.25), lambda f: LEAD.W(f, 0, 0, 1.25), 32, 4)              # morning walk
ck(1435, lambda f: LEAD.W(f, 1.1, -1.6, 1.30), lambda f: LEAD.W(f, 0, 0, 1.3), 32, 4)
ck(1436, lambda f: EMP.W(f, -0.65, 0.22, 1.65), rel(eyes_of(LEAD), (0, 0, -0.05)), 40, 2.8)        # over the street man's soft shoulder
ck(1485, lambda f: EMP.W(f, -0.55, 0.18, 1.62), rel(eyes_of(LEAD), (0, 0, -0.05)), 45, 2.8)
ck(1486, lambda f: LEAD.W(f, 0.62, 1.35, 1.45), lambda f: LEAD.W(f, 0.62, 0.0, 1.20), 16, 4)          # side two-shot from the facade side, both in frame (0.95 m at 30 mm framed only the wall between them)
ck(1530, lambda f: LEAD.W(f, 0.62, 1.29, 1.45), lambda f: LEAD.W(f, 0.62, 0.0, 1.20), 16, 4)
ck(1531, rel(eyes_of(LEAD), (0.68, -0.18, -0.08)), rel(eyes_of(LEAD), (0, 0, -0.02)), 55, 2.8)
ck(1580, rel(eyes_of(LEAD), (0.55, -0.12, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.02)), 58, 2.8)
ck(1581, lambda f: LOC(SO, 29.0, 3.55, 1.45), lambda f: LOC(SO, 30.0, 5.25, 1.45), 24, 4)
ck(1615, lambda f: LOC(SO, 29.1, 3.65, 1.6), lambda f: LOC(SO, 29.9, 5.3, 1.6), 24, 4)
ck(1630, lambda f: LOC(SO, 29.8, 4.2, 2.6), lambda f: LOC(SO, 29.8, 6.0, 4.6), 24, 5.6)
# ---- S11
ck(2503, lambda f: OL(-5.5, -0.05, 1.35), lambda f: OL(-7.05, -0.25, 1.30), 32, 4)
ck(2545, lambda f: OL(-5.3, 0.0, 1.38), lambda f: OL(-6.9, -0.25, 1.32), 34, 4)
ck(2546, lambda f: LEAD.W(f, -1.25, 0.25, 1.70), lambda f: LEAD.W(f, 1.6, 0, 1.40), 28, 4)
ck(2590, lambda f: LEAD.W(f, -1.15, 0.20, 1.68), lambda f: LEAD.W(f, 1.6, 0, 1.40), 28, 4)
ck(2591, lambda f: LEAD.W(f, 1.40, -0.55, 1.18), rel(eyes_of(LEAD), (0, 0, -0.06)), 32, 2.8)   # pulled back: the top of his head was cropped
ck(2630, lambda f: LEAD.W(f, 1.30, -0.20, 1.20), rel(eyes_of(LEAD), (0, 0, -0.06)), 32, 2.8)
ck(2631, lambda f: OL(0.75, -0.30, DZ + 0.16), lambda f: OL(0.0, -0.40, DZ + 0.02), 30, 5.6)
ck(2675, lambda f: OL(0.65, -0.20, DZ + 0.20), lambda f: OL(0.0, -0.40, DZ + 0.05), 30, 5.6)
ck(2676, lambda f: OL(1.55, 0.05, 1.50), rel(eyes_of(LEAD), (0, 0, -0.04)), 50, 2.8)
ck(2749, lambda f: OL(1.30, -0.05, 1.52), rel(eyes_of(LEAD), (0, 0, -0.04)), 55, 2.8)
# ---- S12
TD = lambda d: (lambda f, d=V(d): (sc.frame_set(f), TAB.matrix_world.translation + d)[1])
ck(2750, lambda f: OL(-0.40, 0.42, DZ + 0.26), TD((0, 0, 0.0)), 35, 5.6)
ck(2795, lambda f: OL(-0.30, 0.20, DZ + 0.28), TD((0, 0, 0.0)), 35, 5.6)
ck(2796, TD((0.02, -0.26, 0.30)), TD((0, -0.01, 0)), 50, 8)
ck(2840, TD((0.01, -0.21, 0.25)), TD((0, -0.01, 0)), 52, 8)
ck(2841, rel(eyes_of(LEAD), (0.28, 0.62, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(2890, rel(eyes_of(LEAD), (0.18, 0.55, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 58, 2.8)
# v203 director audit: ~6 s of tablet-only shots -> 1-1.25 s inserts that hold the ticks (3014 face, 3060 voice,
# 3112 fingerprints, 3202 name), intercut with MAIN's face.
ck(2891, TD((0.0, -0.18, 0.36)), TD((0, 0.0, 0)), 40, 8)                                            # contract opens (2940)
ck(2950, TD((0.0, -0.15, 0.32)), TD((0, 0.01, 0)), 42, 8)
ck(2951, rel(eyes_of(LEAD), (0.25, 0.60, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)       # his face
ck(2995, rel(eyes_of(LEAD), (0.20, 0.55, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 58, 2.8)
ck(2996, TD((0.18, -0.26, 0.26)), TD((-0.03, 0.04, 0)), 45, 16)                                     # face + voice ticks
ck(3070, TD((0.13, -0.22, 0.23)), TD((-0.03, 0.03, 0)), 48, 16)
ck(3071, rel(eyes_of(LEAD), (-0.25, 0.58, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)      # his face
ck(3100, rel(eyes_of(LEAD), (-0.20, 0.54, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 58, 2.8)
ck(3101, TD((0.06, -0.18, 0.20)), TD((-0.02, -0.02, 0)), 50, 16)                                    # fingerprints tick
ck(3150, TD((0.05, -0.15, 0.18)), TD((-0.02, -0.02, 0)), 52, 16)
ck(3151, rel(eyes_of(LEAD), (-0.30, 0.55, -0.08)), rel(eyes_of(LEAD), (0, 0, -0.03)), 60, 2.8)
ck(3180, rel(eyes_of(LEAD), (-0.22, 0.48, -0.07)), rel(eyes_of(LEAD), (0, 0, -0.03)), 62, 2.8)
ck(3181, TD((0.0, -0.22, 0.24)), TD((-0.01, -0.05, 0)), 48, 16)
ck(3240, TD((0.0, -0.18, 0.21)), TD((-0.01, -0.05, 0)), 50, 16)
# ---- S13
ck(3241, lambda f: OL(0.50, -0.45, 1.02), TD((0, 0, 0)), 32, 4)
ck(3285, lambda f: OL(0.45, -0.55, 1.10), TD((0, 0, 0)), 32, 4)
ck(3286, lambda f: OL(-0.60, 0.30, 0.90), lambda f: OL(0.0, -0.45, 1.40), 24, 4)
ck(3330, lambda f: OL(-0.50, 0.25, 0.98), lambda f: OL(0.0, -0.45, 1.45), 24, 4)
ck(3331, rel(eyes_of(LEAD), (0.30, 0.62, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
ck(3375, rel(eyes_of(LEAD), (0.20, 0.55, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(3376, lambda f: OL(1.30, 0.45, DZ - 0.05), lambda f: OL(0.32, 0.55, DZ - 0.14), 32, 5.6)   # from the desk end: his hand under the desk edge (the old angle saw only the chair back)
ck(3420, lambda f: OL(1.24, 0.46, DZ - 0.06), lambda f: OL(0.32, 0.55, DZ - 0.14), 32, 5.6)
ck(3421, rel(eyes_of(LEAD), (0.72, 0.30, -0.32)), rel(eyes_of(LEAD), (0, 0, -0.20)), 35, 4)
ck(3470, rel(eyes_of(LEAD), (0.62, 0.28, -0.28)), rel(eyes_of(LEAD), (0, 0, -0.18)), 38, 4)
ck(3471, rel(eyes_of(LEAD), (0.15, 0.75, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.02)), 55, 2.8)
ck(3529, rel(eyes_of(LEAD), (0.08, 0.45, -0.03)), rel(eyes_of(LEAD), (0, 0, -0.02)), 62, 2.8)
# ---- S14
ck(3530, lambda f: OL(-5.3, 0.65, 0.70), lambda f: (GD1.W(max(f, 3548), 0, 0, 1.15) + GD2.W(max(f, 3548), 0, 0, 1.15)) * 0.5, 24, 5.6)   # v202: track the guards (they walked out of a fixed frame -> empty corner)
ck(3570, lambda f: OL(-5.1, 0.55, 0.75), lambda f: (GD1.W(max(f, 3548), 0, 0, 1.15) + GD2.W(max(f, 3548), 0, 0, 1.15)) * 0.5, 24, 5.6)
ck(3571, lambda f: OL(-3.4, -0.15, 0.25), lambda f: GD1.W(f, 0, 0, 0.35), 24, 4)
ck(3615, lambda f: OL(-3.1, -0.20, 0.30), lambda f: GD1.W(f, 0, 0, 0.45), 24, 4)
ck(3616, rel(eyes_of(LEAD), (-0.70, 0.22, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 50, 2.8)
ck(3660, rel(eyes_of(LEAD), (-0.58, 0.15, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(3661, lambda f: OL(-1.05, -1.25, 1.05), hand_of(GD1, 'R', (0, 0, 0.06)), 50, 2.8)
ck(3705, lambda f: OL(-1.00, -1.22, 1.08), hand_of(GD1, 'R', (0, 0, 0.08)), 52, 2.8)
ck(3706, obj_at(SCAN, (0.0, 0.12, -0.28)), rel(eyes_of(LEAD), (0, 0, 0)), 35, 4)
ck(3750, obj_at(SCAN, (0.0, 0.12, -0.24)), rel(eyes_of(LEAD), (0, 0, 0)), 38, 4)
ck(3751, rel(eyes_of(LEAD), (-0.22, 0.07, 0.0)), rel(eyes_of(LEAD), (0, 0.03, 0)), 85, 4)
ck(3795, rel(eyes_of(LEAD), (-0.19, 0.05, 0.0)), rel(eyes_of(LEAD), (0, 0.03, 0)), 85, 4)
ck(3796, lambda f: DOORP + V((-0.06, 0.58, -0.06)), lambda f: DOORP + V((0, 0, -0.04)), 40, 8)   # v203: IDENTITY NOT RECOGNIZED on the door scanner (physical screen, pad below)
ck(3830, lambda f: DOORP + V((-0.05, 0.52, -0.05)), lambda f: DOORP + V((0, 0, -0.04)), 42, 8)
ck(3831, rel(eyes_of(LEAD), (-1.05, 0.31, 0.02)), rel(eyes_of(LEAD), (0, 0, 0.20)), 36, 4)
ck(3850, rel(eyes_of(LEAD), (-0.95, 0.28, 0.02)), rel(eyes_of(LEAD), (0, 0, 0.20)), 38, 4)
ck(3851, rel(eyes_of(LEAD), (-0.62, -0.35, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 50, 2.8)
ck(3905, rel(eyes_of(LEAD), (-0.52, -0.28, -0.04)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
# ---- S15
ck(3906, lambda f: OL(0.4, 0.2, 1.45), lambda f: LEAD.W(f, 0, 0, 1.35), 30, 4)
ck(3950, lambda f: OL(0.2, -0.9, 1.45), lambda f: LEAD.W(f, 0, 0, 1.35), 32, 4)
ck(3951, lambda f: PADP + V((0.26, 0.20, 0.03)), lambda f: PADP + V((0.0, 0.02, -0.01)), 50, 8)
ck(3995, lambda f: PADP + V((0.22, 0.17, 0.02)), lambda f: PADP + V((0.0, 0.02, -0.01)), 52, 8)
ck(3996, lambda f: PADP + V((0.16, 0.40, 0.12)), lambda f: PADP + V((0, 0, -0.02)), 45, 8)   # v203: pad, thumb and hand read together (the macro was a blob of hand)
ck(4040, lambda f: PADP + V((0.13, 0.34, 0.10)), lambda f: PADP + V((0, 0, -0.02)), 48, 8)
ck(4041, lambda f: PADP + V((-0.24, 0.30, 0.06)), lambda f: PADP, 40, 8)   # off to the side: the straight-on lens sat inside his hand (black frames)
ck(4090, lambda f: PADP + V((-0.22, 0.26, 0.05)), lambda f: PADP, 40, 8)
# soft pad-screen glow on his face for FINGERPRINT INVALID (the face camera looked back at him from the unlit pad wall: silhouette)
sc.frame_set(4115); _eye = RIGO.matrix_world @ RIGO.pose.bones[P_ + 'Head'].head
PGL = OB.new('PadFaceGlow', bpy.data.lights.new('PadFaceGlow', 'AREA')); sc.collection.objects.link(PGL)
PGL.location = PADP + V((0.15, 0.12, 0.20)); PGL.data.size = 0.5; PGL.data.energy = 4; PGL.data.color = (1.0, 0.82, 0.78)
PGL.rotation_euler = (_eye - PGL.location).to_track_quat('-Z', 'Y').to_euler()
for _f, _h in ((1, True), (3940, False), (4150, True)): PGL.hide_render = _h; PGL.keyframe_insert('hide_render', frame=_f)
ck(4091, rel(eyes_of(LEAD), (0.45, -0.28, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 50, 2.8)
ck(4140, rel(eyes_of(LEAD), (0.40, -0.22, -0.04)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
# ---- S16 (POV = 10 cm in front of his eyes, looking at the object in his hand)
POVC = lambda f: EYES(LEAD, f) + LEAD.WD(f, (0.10, 0, -0.03))
ck(4141, rel(eyes_of(LEAD), (0.12, 0.62, -0.06)), rel(eyes_of(LEAD), (0, 0, -0.03)), 50, 2.8)
ck(4180, rel(eyes_of(LEAD), (0.08, 0.50, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
for f0, f1, o in ((4181, 4330, PH_L), (4331, 4375, CARD), (4376, 4485, CARD), (4486, 4600, PASS)):
    ck(f0, POVC, obj_at(o), 26, 5.6); ck((f0 + f1) // 2, POVC, obj_at(o), 27, 5.6); ck(f1, POVC, obj_at(o), 28, 5.6)
ck(4601, rel(eyes_of(LEAD), (0.10, 0.52, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
ck(4630, rel(eyes_of(LEAD), (0.06, 0.45, -0.04)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(4631, lambda f: LEAD.W(f, -0.55, -0.25, 1.70), lambda f: OL(EXo, Y0o, 1.9), 35, 4)
ck(4660, lambda f: LEAD.W(f, -0.50, -0.22, 1.70), lambda f: OL(EXo, Y0o, 2.3), 40, 4)
# ---- S17
ck(4661, lambda f: OL(EXo + 0.15, Y0o + 0.85, 2.30), lambda f: OL(EXo, Y0o + 0.08, 2.62), 55, 8)
ck(4705, lambda f: OL(EXo + 0.10, Y0o + 0.70, 2.32), lambda f: OL(EXo, Y0o + 0.08, 2.60), 58, 8)
ck(4706, lambda f: LEAD.W(f, -0.55, -0.25, 1.68), lambda f: OL(EXo, Y0o - 0.8, 1.45), 40, 2.8)
ck(4750, lambda f: LEAD.W(f, -0.50, -0.22, 1.68), lambda f: OL(EXo, Y0o - 0.6, 1.45), 42, 2.8)
ck(4751, lambda f: OL(EXo + 0.55, -1.45 + 0, 0.20) + V((0, 0, 0)) * 0 + (OO - OO), lambda f: DBL.W(f, 0.1, 0, 0.12), 35, 4)
ck(4800, lambda f: OL(EXo + 0.65, -1.55, 0.25), lambda f: DBL.W(f, 0.1, 0, 0.14), 35, 4)
ck(4801, lambda f: DBL.W(f, 0.95, 0.25, 1.15), lambda f: DBL.W(f, 0.17, 0, 1.05), 50, 4)
ck(4850, lambda f: DBL.W(f, 0.85, 0.20, 1.35), lambda f: DBL.W(f, 0.10, 0, 1.35), 50, 4)
ck(4851, lambda f: LEAD.W(f, -0.45, -0.22, 1.70), rel(eyes_of(DBL), (0, 0, -0.03)), 60, 2.8)
ck(4910, lambda f: LEAD.W(f, -0.40, -0.20, 1.70), rel(eyes_of(DBL), (0, 0, -0.03)), 65, 2.8)
# ---- S18
FRONT = lambda act, d: (lambda f, act=act, d=V(d): EYES(act, f) + act.WD(f, d))
ck(4911, FRONT(LEAD, (0.60, 0.15, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
ck(4950, FRONT(LEAD, (0.50, 0.12, -0.04)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(4951, FRONT(DBL, (0.45, 0.10, -0.06)), rel(eyes_of(DBL), (0, 0, -0.06)), 55, 2.8)
ck(4995, FRONT(DBL, (0.40, 0.08, -0.06)), rel(eyes_of(DBL), (0, 0, -0.06)), 58, 2.8)
ck(4996, lambda f: PADP + V((0.48, 0.38, 0.10)), lambda f: PADP + V((0, 0.05, 0)), 40, 5.6)
ck(5040, lambda f: PADP + V((0.40, 0.33, 0.08)), lambda f: PADP + V((0, 0.05, 0)), 42, 5.6)
ck(5041, FRONT(LEAD, (0.55, 0.10, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.03)), 52, 2.8)
ck(5085, FRONT(LEAD, (0.48, 0.08, -0.04)), rel(eyes_of(LEAD), (0, 0, -0.03)), 55, 2.8)
ck(5086, lambda f: OL(0.82, 0.70, 1.22), obj_at(EMS), 45, 8)
ck(5125, lambda f: OL(0.70, 0.66, 1.18), obj_at(EMS), 50, 8)
ck(5126, lambda f: GD1.W(f, 0.45, -0.75, 1.10), hand_of(GD1, 'R', (0, 0, 0.06)), 50, 2.8)
ck(5170, lambda f: GD1.W(f, 0.50, -0.70, 1.12), hand_of(GD1, 'R', (0, 0, 0.08)), 52, 2.8)
ck(5171, obj_at(SCAN, (0.0, 0.12, -0.28)), rel(eyes_of(DBL), (0, 0, 0)), 35, 4)
ck(5215, obj_at(SCAN, (0.0, 0.12, -0.24)), rel(eyes_of(DBL), (0, 0, 0)), 38, 4)
ck(5216, lambda f: LEAD.W(f, -0.50, -0.22, 1.70), rel(eyes_of(DBL), (0, 0, 0.20)), 40, 2.8)
ck(5261, lambda f: LEAD.W(f, -0.42, -0.19, 1.70), rel(eyes_of(DBL), (0, 0, 0.18)), 44, 2.8)
ck(5262, lambda f: DOORP + V((0.12, 0.62, 0.26)), lambda f: DOORP + V((0, 0, -0.02)), 42, 8)   # high and right: the DOUBLE walks off to the elevator on the left   # v203: IDENTITY VERIFIED on the door scanner
ck(5290, lambda f: DOORP + V((0.10, 0.56, 0.24)), lambda f: DOORP + V((0, 0, -0.02)), 45, 8)
ck(5291, FRONT(LEAD, (0.55, 0.12, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.04)), 50, 2.8)
ck(5340, FRONT(LEAD, (0.48, 0.10, -0.05)), rel(eyes_of(LEAD), (0, 0, -0.04)), 52, 2.8)
# ---- S19
ck(5341, lambda f: LEAD.W(f, -0.45, 1.75, 1.55), lambda f: LEAD.W(f, -0.20, 0.10, 1.25), 30, 4)   # v203: wide enough for the guards' bodies (only an arm showed)
ck(5385, lambda f: LEAD.W(f, -0.40, 1.62, 1.55), lambda f: LEAD.W(f, -0.20, 0.10, 1.25), 30, 4)
ck(5386, lambda f: OL(1.2, -2.05, 0.55), lambda f: LEAD.W(f, 0, 0, 1.3), 26, 4)
ck(5430, lambda f: OL(1.1, -2.00, 0.60), lambda f: LEAD.W(f, 0, 0, 1.3), 28, 4)
ck(5431, lambda f: LEAD.W(f, 1.05, -0.12, 1.45), hand_of(LEAD, 'R'), 30, 4)
ck(5475, lambda f: LEAD.W(f, 0.95, -0.10, 1.45), hand_of(LEAD, 'R'), 30, 4)
ck(5476, lambda f: LEAD.W(f, 0.75, 0.06, 1.55), rel(eyes_of(LEAD), (0, 0, -0.03)), 45, 2.8)
ck(5525, lambda f: LEAD.W(f, 0.65, 0.04, 1.55), rel(eyes_of(LEAD), (0, 0, -0.03)), 48, 2.8)
ck(5526, lambda f: OL(-2.2, 0.9, 1.1), lambda f: LEAD.W(f, 0, 0, 1.0), 22, 5.6)
ck(5580, lambda f: OL(-2.6, 1.0, 1.15), lambda f: LEAD.W(f, 0, 0, 1.1), 22, 5.6)
ck(5581, lambda f: OL(-5.5, -0.35, 1.45), lambda f: OL(-7.05, -0.30, 1.40), 30, 5.6)
ck(5634, lambda f: OL(-5.7, -0.35, 1.48), lambda f: OL(-7.05, -0.30, 1.42), 32, 5.6)
# ---- S20
ck(5635, lambda f: OL(-7.7, -0.22, 1.66), rel(eyes_of(DBL), (0, 0, -0.03)), 55, 2.8)
ck(5680, lambda f: OL(-7.6, -0.20, 1.66), rel(eyes_of(DBL), (0, 0, -0.03)), 60, 2.8)
ck(5681, FRONT(DBL, (0.62, 0.02, -0.04)), rel(eyes_of(DBL), (0, 0, -0.02)), 55, 4)   # whole head (the 70 mm ECU cropped his forehead)
ck(5725, FRONT(DBL, (0.54, 0.0, -0.04)), rel(eyes_of(DBL), (0, 0, -0.02)), 58, 4)
ck(5726, lambda f: OL(0.95, -1.95, 0.70), lambda f: DBL.W(f, 0, 0, 1.0), 28, 4)
ck(5775, lambda f: OL(0.85, -1.90, 0.75), lambda f: DBL.W(f, 0, 0, 0.95), 28, 4)
ck(5776, lambda f: OL(-0.40, 0.42, DZ + 0.26), TD((0, 0, 0.0)), 35, 5.6)
ck(5830, lambda f: OL(-0.30, 0.20, DZ + 0.28), TD((0, 0, 0.0)), 35, 5.6)
ck(5831, TD((0.26, -0.10, 0.26)), TD((0.0, -0.06, 0.02)), 42, 8)
ck(5890, TD((0.22, -0.08, 0.24)), TD((0.0, -0.06, 0.02)), 44, 8)
ck(5891, FRONT(DBL, (0.55, 0.10, -0.05)), rel(eyes_of(DBL), (0, 0, -0.03)), 52, 2.8)
ck(5955, FRONT(DBL, (0.45, 0.08, -0.04)), rel(eyes_of(DBL), (0, 0, -0.03)), 55, 2.8)
# ---- S21
ck(5956, TD((0.02, -0.20, 0.25)), TD((0, 0.0, 0)), 50, 8)
ck(5985, TD((0.01, -0.13, 0.17)), TD((0, 0.0, 0)), 52, 8)
ck(5986, TD((0.0, -0.06, 0.08)), TD((0, 0.05, 0)), 55, 8)
ck(6005, TD((0.0, -0.02, 0.03)), TD((0, 0.07, 0)), 55, 8)
# ending (v203, client rule Dec 28: no logo/end card): stay inside the ring on the stranger as the flashes fire and the
# scan builds his new face; a slow push in to the end of the film (credit line over the last 2 s of this shot).
ck(6006, lambda f: LOC(BO, 1.15, -0.80, 1.40), rel(eyes_of(EMP), (0, 0, -0.15)), 32, 4)   # whole head always in frame (it cut at the neck)
ck(6060, lambda f: LOC(BO, 0.98, -0.66, 1.36), rel(eyes_of(EMP), (0, 0, -0.15)), 38, 4)
ck(6113, lambda f: LOC(BO, 0.82, -0.55, 1.32), rel(eyes_of(EMP), (0, 0, -0.15)), 45, 4)
print('CAMQ', len(CAMQ))
