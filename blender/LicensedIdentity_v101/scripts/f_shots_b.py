# exec'd by s02_film.py - shots 11-21 (office climax, loop) + props in hands + micro-motion.
def door_key(f, open_):
    for d_, y0, y1 in ((door_L, -0.5, -1.45), (door_R, 0.5, 1.45)):
        d_.location.y = y1 if open_ else y0; d_.keyframe_insert("location", index=1, frame=f)


def el_key(f, open_):
    for d_, x0, x1 in ((el_dl, EL.x - 0.34, EL.x - 1.02), (el_dr, EL.x + 0.34, EL.x + 1.02)):
        d_.location.x = x1 if open_ else x0; d_.keyframe_insert("location", index=0, frame=f)


door_key(1, False); el_key(1, False)
for p_ in pad_states[1:] + pad_states_n[1:] + [pad_msg_bad, pad_msg_ok]:
    p_.hide_render = True
LV = Vector((100.4, -0.72))      # LEAD's spot at the desk (faces +Y = yaw 180)
EMP.sit(L[13] - 1, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=8)
CH_VIS.keyframe_insert("location", frame=L[13] - 1)
CH_VIS.location = (98.6, -1.6, 0); CH_VIS.keyframe_insert("location", frame=L[13])

# ================================================================== S11  RUSHING BACK  2510-2759
f0, f1 = L[13], L[14] - 1
door_key(f0 - 30, False); door_key(f0, True); door_key(2620, True); door_key(2660, False)
LEAD.walk([(107.6, -0.2), (103.5, -0.9), (LV.x, LV.y)], f0 + 2, 2700, stride=0.95, lean=10)
LEAD.stand(2706, LV, 180, flex=6)
LEAD.face(f0, smile=-0.8, brow=-1.0, jaw=0.15); LEAD.face(2700, smile=-0.9, brow=-1.0, jaw=0.5)
# palms slap flat on the desk edge, lean in
for s in "LR":
    sx = 1 if s == "L" else -1
    LEAD.hand(2712, s, (sx * 0.36, -0.40, DESK_TOP + 0.06), (sx * 0.2, -1, -0.03), (0, 0, -1), pose="flat_palm", pole_char=(sx * 0.75, 0.2, DESK_TOP + 0.35))
    LEAD.hand(f1, s, (sx * 0.36, -0.40, DESK_TOP + 0.06), (sx * 0.2, -1, -0.03), (0, 0, -1), pose="flat_palm", pole_char=(sx * 0.75, 0.2, DESK_TOP + 0.35))
LEAD.stand(2716, LV, 180, crouch=0.06, flex=24); LEAD.spine(2716, flex=16, head=(-6, 0))
LEAD.talk(2716, f1, amp=0.75, seed=21, base=dict(smile=-0.9, brow=-1.0))
LEAD.blink(f0, f1, seed=17)
# EMP keeps typing on the flat tablet, then looks up with a small smile
S.frame_set(0)
TAB_FLAT = (Vector((DESK.x, DESK.y + 0.38, DESK_TOP + 0.007)), Vector((0, 0, 0)))
def tab_key(f, loc, rot):
    tablet.location = loc; tablet.rotation_euler = [R_(a) for a in rot]
    tablet.keyframe_insert("location", frame=f); tablet.keyframe_insert("rotation_euler", frame=f)
tab_key(L[3] + 2, TAB_FLAT[0], (0, 0, 0))
tab_key(L[3] + 1, (DESK.x + 0.05, DESK.y - 0.18, DESK_TOP + 0.1), (62, 0, 0))
vis_obj([TAB_SCR["emp_mon"]], L[3] + 2, L[14] + 40)
for f in range(f0, 2700, 10):
    rr = random.Random(f)
    for s in "LR":
        sx = 1 if s == "L" else -1
        EMP.hand(f, s, (sx * 0.08 + rr.uniform(-0.01, 0.01), -0.62, DESK_TOP + 0.075 + rr.uniform(0, 0.012)), (0, -1, -0.1), (0, 0, -1), pose="relaxed",
                 pole_char=(sx * 0.5, 0.2, DESK_TOP + 0.2))
EMP.spine(f0, flex=14, head=(18, 0)); EMP.spine(2700, flex=8, head=(-4, 0)); EMP.face(2705, smile=0.45, brow=0.2)
EMP.blink(f0, L[21], seed=18)
# camera: steadicam behind him through the door, then a whip-orbit to the front, low, desk edge in the foreground
ck(f0, (109.6, 0.4, 1.55), (106.5, -0.3, 1.4), 28)
ck(2620, (105.2, -1.9, 1.5), (101.8, -0.6, 1.3), 28)
ck(2690, (102.2, -2.0, 1.2), (100.4, -0.3, 1.25), 26)
ck(2712, (101.45, 0.55, 1.2), (100.4, -0.72, 1.55), 24)     # v3: his head in frame (was cut at the plant)
ck(f1, (101.35, 0.65, 1.2), (100.4, -0.7, 1.55), 26)

# ================================================================== S12  THE CONTRACT  2760-3259
f0, f1 = L[14], L[19] - 1
TPOS = Vector((DESK.x + 0.05, DESK.y + 0.24, DESK_TOP + 0.007))
tab_key(f0 + 10, TAB_FLAT[0], (0, 0, 0)); tab_key(f0 + 55, TPOS, (0, 0, 180))
EMP.hand(f0 + 10, "R", (-0.02, -0.64, DESK_TOP + 0.06), (0, -1, -0.03), (0, 0, -1), pose="flat_palm", pole_char=(-0.5, 0.2, DESK_TOP + 0.25))
tp_c = world_to_char(EMP, TPOS + Vector((0, 0.13, 0.03))) if False else None
EMP.stand  # (EMP stays seated)
EMP.sit(f0 + 55, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=22)
EMP.hand(f0 + 55, "R", (-0.20, -0.86, DESK_TOP + 0.06), (0, -1, -0.03), (0, 0, -1), pose="flat_palm", pole_char=(-0.5, 0.2, DESK_TOP + 0.25))
EMP.hand(f0 + 70, "R", (-0.22, -0.80, DESK_TOP + 0.09), (0, -1, -0.4), (0, 0, -1), pose="relaxed", pole_char=(-0.5, 0.2, DESK_TOP + 0.25))
EMP.hand(f0 + 10, "L", (0.2, -0.55, DESK_TOP + 0.075), (0, -1, -0.05), (0, 0, -1), pose="relaxed", pole_char=(0.6, 0.2, DESK_TOP + 0.2))
for nm, a_, b_ in (("emp_mon", 1, 2819), ("contract_0", 2820, 3030), ("contract_1", 3031, 3064), ("contract_2", 3065, 3114), ("contract_3", 3115, 3210), ("contract_4", 3211, L[20] + 20)):
    if nm != "emp_mon": vis_obj([TAB_SCR[nm]], a_, b_)
vis_obj([TAB_SCR["emp_mon"]], L[3] + 2, 2819)
bpy.context.view_layer.update()
# row taps: index fingertip just above the row, one per noun
rows_y = [0.055, 0.020, -0.015, -0.05]  # tablet-local y of the rows (screen 0.21 tall)
for k, (ft, icon) in enumerate(((3031, "icon_face"), (3065, "icon_wave"), (3115, "icon_print"), (3211, "icon_id"))):
    S.frame_set(ft)
    rw = tablet.matrix_world @ Vector((0.06, rows_y[k], 0.004))
    pc = world_to_char(EMP, rw)
    EMP.hand(ft - 12, "R", (pc.x, pc.y + 0.06, pc.z + 0.10), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
    EMP.hand(ft - 2, "R", (pc.x, pc.y + 0.06, pc.z + 0.075), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
    EMP.hand(ft + 8, "R", (pc.x, pc.y + 0.06, pc.z + 0.11), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
    ic = ICON[icon]; tw = tablet.matrix_world @ Vector((-0.08, rows_y[k], 0.02))
    ic.location = tw; ic.rotation_euler = (R_(70), 0, 0); ic.scale = (0.3, 0.3, 0.3)
    ic.keyframe_insert("location", frame=ft); ic.keyframe_insert("scale", frame=ft)
    ic.location = tw + Vector((-0.25 + 0.17 * k, 0.55, 0.55)); ic.scale = (1, 1, 1)
    ic.keyframe_insert("location", frame=ft + 30); ic.keyframe_insert("scale", frame=ft + 30)
    ic.location = tw + Vector((-0.3 + 0.18 * k, 0.75, 0.62)); ic.keyframe_insert("location", frame=L[19] + 60)
    vis_obj([ic], ft, L[19] + 60)
for f, sm, br in ((f0, 0.3, 0.1), (2900, 0.45, 0.3), (3100, 0.5, 0.2), (f1, 0.55, 0.4)):
    EMP.face(f, smile=sm, brow=br); EMP.spine(f, flex=20, head=(24, 0))
# LEAD: anger draining to disbelief, hands still on the desk, eyes on each icon
LEAD.stand(f0, LV, 180, crouch=0.05, flex=22)
for f, hd, sm, br, jw in ((f0, (10, 0), -0.8, -0.9, 0.2), (2900, (24, 0), -0.6, -0.4, 0.1), (3040, (14, -8), -0.5, 0.4, 0.3), (3080, (10, 6), -0.6, 0.6, 0.35),
                          (3130, (6, -10), -0.7, 0.8, 0.4), (3220, (2, 4), -0.8, 1.0, 0.5), (f1, (4, 0), -0.8, 1.0, 0.5)):
    LEAD.spine(f, flex=18, head=hd); LEAD.face(f, smile=sm, brow=br, jaw=jw)
LEAD.blink(f0, f1, seed=19)
# camera: from LEAD's right-front (3/4 face + the floating terms icons), drifting toward the icons, then onto his face
# (was a static top-down hold over his back for ~9 s)
ck(f0, (101.05, -1.3, 1.75), (100.0, 0.75, 1.0), 28)     # v3: over LEAD's shoulder onto the employee calmly opening the contract       # LEAD's face: he leans over the desk, head at (100.4, -0.2, 1.45)
ck(2990, (101.0, -1.2, 1.72), (100.0, 0.7, 1.0), 30)
ck(3060, (101.25, -0.25, 1.5), (100.15, 0.6, 1.32), 28)       # pan to EMP and the floating terms icons
ck(3140, (101.1, 0.0, 1.55), (100.1, 0.75, 1.38), 30)
ck(3200, (101.45, 0.4, 1.56), (100.4, -0.18, 1.44), 32)
ck(f1, (101.35, 0.33, 1.55), (100.4, -0.18, 1.46), 34)

# ================================================================== S13  "I'M THE ORIGINAL"  3260-3541
f0, f1 = L[19], L[20] - 1
# LEAD snatches the tablet in a two-hand grip, lifts and shakes it, slaps it down, then points at his own chest
def tab_world(f, loc, rot):
    tab_key(f, loc, rot)


tab_world(f0 + 10, TPOS, (0, 0, 180))
LEAD.stand(f0, LV, 180, crouch=0.05, flex=22)
TL = [(f0 + 28, Vector((LV.x, LV.y + 0.36, 1.18)), (75, 0, 180)), (3320, Vector((LV.x, LV.y + 0.40, 1.28)), (78, 0, 186)), (3335, Vector((LV.x + 0.03, LV.y + 0.40, 1.30)), (78, 0, 174)),
      (3350, Vector((LV.x - 0.03, LV.y + 0.40, 1.28)), (80, 0, 186)), (3365, Vector((LV.x, LV.y + 0.40, 1.29)), (78, 0, 180)), (3420, Vector((LV.x, LV.y + 0.42, 1.25)), (76, 0, 180)),
      (3445, Vector((LV.x, LV.y + 0.52, DESK_TOP + 0.007)), (0, 0, 180))]
for f, loc, rot in TL:
    tab_world(f, loc, rot)
bpy.context.view_layer.update()
for f, loc, rot in [(f0 + 10, TPOS, (0, 0, 180))] + TL:
    S.frame_set(f); M = tablet.matrix_world
    for s, ex in (("L", 1), ("R", -1)):
        sx = 1 if s == "L" else -1
        edge = M @ Vector((ex * (TAB_W / 2 + 0.012), -0.02, -0.004))
        pc = world_to_char(LEAD, edge)
        LEAD.hand(f, s, (pc.x + sx * 0.02, pc.y + 0.03, pc.z - 0.01), (-sx * 0.6, -0.5, 0.3), (-sx, 0, 0.2), pose="wrap_grip", pole_char=(sx * 0.6, 0.25, 0.9))
LEAD.stand(3290, LV, 180, crouch=0.0, flex=4); LEAD.spine(3290, flex=4, head=(-4, 0))
LEAD.talk(3300, 3520, amp=0.8, seed=22, base=dict(smile=-0.9, brow=-1.0))
for f in (3330, 3360, 3390):
    LEAD.spine(f, flex=2, twist=(6 if f % 60 else -6), head=(-6, 10 if f % 60 else -10))
# drop the tablet, point at his own chest on "original" (fingertip 4 cm off the tee)
LEAD.arms_idle(3462, sides="L")
LEAD.hand(3478, "R", (-0.02, -0.26, 1.28), (0.35, 0.9, -0.1), (0, 0, -1), pose="point", pole_char=(-0.6, -0.1, 1.0))
LEAD.hand(3500, "R", (-0.02, -0.25, 1.29), (0.35, 0.9, -0.1), (0, 0, -1), pose="point", pole_char=(-0.6, -0.1, 1.0))
LEAD.spine(3478, flex=-6, head=(-10, 0)); LEAD.arms_idle(3530, sides="R")
LEAD.blink(f0, f1, seed=20)
EMP.sit(3300, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=-4); EMP.spine(3300, flex=-6, head=(-6, 0)); EMP.face(3300, smile=0.6, brow=0.5)
desk_hands(EMP, 3300)
bpy.context.view_layer.update()
bc = world_to_char(EMP, btn.location)
EMP.hand(3505, "R", (bc.x, bc.y + 0.06, bc.z + 0.09), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
EMP.hand(3515, "R", (bc.x, bc.y + 0.06, bc.z + 0.07), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
EMP.hand(3535, "R", (bc.x, bc.y + 0.06, bc.z + 0.12), (0, -1, -0.9), (0, 0.3, -1), pose="point", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
EMP.sit(3510, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=10)
lm_ = lock_led.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
lm_.default_value = 0; lm_.keyframe_insert("default_value", frame=3516); lm_.default_value = 25; lm_.keyframe_insert("default_value", frame=3520)
ck(f0, (DESK.x + 1.0, DESK.y + 0.6, 0.95), (LV.x, LV.y, 1.35), 24)
ck(3400, (DESK.x + 0.95, DESK.y + 0.75, 1.15), (LV.x, LV.y, 1.45), 26)
ck(3480, (DESK.x + 0.85, DESK.y + 0.8, 1.25), (LV.x, LV.y, 1.45), 28)
ck(3512, (DESK.x + 0.9, DESK.y + 0.75, 1.3), (LV.x, LV.y, 1.45), 28)
ck(f1, (DESK.x + 1.5, DESK.y + 0.6, 1.5), (LV.x, LV.y, 1.4), 24)     # v3: stays on LEAD (it panned to an empty office)

# ================================================================== S14  FACE SCAN: IDENTITY NOT RECOGNIZED  3542-3916
f0, f1 = L[20], L[23] - 1
door_key(f0 - 5, False); door_key(f0 + 15, True); door_key(3700, True); door_key(3740, False)
G1P, G2P = Vector((99.75, -1.45)), Vector((101.2, -1.5))
for g, st, en, sd in ((G1, (107.8, -0.35), G1P, 23), (G2, (108.3, 0.35), G2P, 24)):
    g.vis(f0 - 10, L[37] - 1)
    g.walk([st, (104.5, -1.0), en], f0 + 8, 3655, stride=0.82)
    g.stand(3662, en, yaw_to(en, LV)); g.arms_idle(3662)
    g.face(f0, smile=0.0, brow=-0.3); g.blink(f0, L[37], seed=sd)
# G1 lifts the handheld scanner (lens ring) to LEAD's face
scanner = cyl("Scanner_ring", 0.07, 0.03, (0, 0, -40), m=M_PLASTIC, verts=32, bevel=0.008, rot=(90, 0, 0))
lens_ring = cyl("Scanner_glow", 0.05, 0.034, (0, 0, 0), m=mat("ScanGlow", (0.1, 0.9, 1), emit=(0.2, 0.95, 1), estr=6), verts=32); lens_ring.parent = scanner
handle = box("Scanner_handle", (0.035, 0.035, 0.13), (0, -0.0, -0.09), m=M_PLASTIC, bevel=0.008); handle.parent = scanner
LEAD.stand(3600, LV, 180, crouch=0.0, flex=2); LEAD.arms_idle(3560)
LVB = Vector((LV.x, LV.y - 0.15))   # he steps back from the desk while turning (legs cleared the desk edge by < 0)
LEAD.walk([LV, LVB], 3636, 3664, stride=0.3, arms=False, yaw_fn=lambda f: 180 + 138 * smooth((f - 3636) / 28))
for f_ in list(range(3630, 3668, 4)):      # arms follow the body through the turn (right arm went through his torso)
    LEAD.at_frame(f_); LEAD.arms_side(f_)
LEAD.stand(3666, LVB, 318); LEAD.arms_idle(3666); LEAD.stand(L[23] + 2, LVB, 318); LEAD.arms_idle(L[23] + 2)
for f, hd, sm, br, sq, jw in ((3560, (0, 20), -0.6, -0.6, 0.0, 0.1), (3662, (-2, 0), -0.6, -0.4, 0.0, 0.1), (3700, (-4, -6), -0.5, -0.2, 0.9, 0.1),
                              (3790, (-6, 0), -0.8, 1.0, 0.0, 0.5), (3850, (-8, -4), -0.9, 1.0, 0.0, 0.45), (f1, (-6, 0), -0.9, 0.9, 0.0, 0.3)):
    LEAD.spine(f, flex=0, head=hd); LEAD.face(f, smile=sm, brow=br, squint=sq, jaw=jw)
LEAD.blink(f0, f1, seed=25)
G1.hand(3690, "R", (-0.08, -0.42, 1.48), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.hand(3780, "R", (-0.08, -0.40, 1.46), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.hand(3830, "R", (-0.20, -0.14, 1.0), (0, -0.2, -1), (1, 0, 0), pose="power_fist")
scan_line = plane("Scan_line", 0.3, 0.012, (0, 0, -40), m=mat("ScanLine", (0.2, 1, 1), emit=(0.2, 1, 1), estr=12)); scan_line.visible_shadow = False
# red holo panel above LEAD's head (top third of frame)
S.frame_set(3790); bpy.context.view_layer.update()
hd_w = LEAD.obj.matrix_world @ LEAD.R.PB["head"].head
panel_red.location = hd_w + Vector((-0.08, -0.22, 0.34)); panel_red.rotation_euler = (Vector((99.86, -2.36, 1.7)) - panel_red.location).to_track_quat('Z', 'Y').to_euler()
panel_red.scale = (0.2, 0.2, 0.2); panel_red.keyframe_insert("scale", frame=3790)
panel_red.scale = (0.62, 0.62, 0.62); panel_red.keyframe_insert("scale", frame=3798)   # fits the frame (was cropped)
vis_obj([panel_red], 3790, 3916)
ck(f0, (106.8, -2.6, 1.7), (102.0, -0.4, 1.3), 24)
ck(3662, (101.2, -3.2, 1.6), (100.3, -0.9, 1.5), 26)
ck(3720, (99.95, -2.5, 1.66), (100.38, -0.74, 1.6), 30)
ck(3790, (99.88, -2.38, 1.7), (100.36, -0.74, 1.78), 32)
ck(f1, (99.85, -2.3, 1.72), (100.36, -0.72, 1.8), 32)

# ================================================================== S15  THUMB: FINGERPRINT INVALID  3917-4143
f0, f1 = L[23], L[25] - 1
LP = Vector((PAD.x - 0.05, PAD.y - 0.52))
LEAD.walk([LVB, LP], f0 + 4, 3960, stride=0.55)
LEAD.stand(3966, LP, 180); LEAD.arms_idle(3966, sides="L")
pc = world_to_char(LEAD, Vector((PAD.x - 0.02, PAD.y - 0.07, PAD.z)))
LEAD.hand(3975, "R", (pc.x + 0.03, pc.y + 0.06, pc.z - 0.07), (0, -0.15, 1), (1, 0, 0), pose="flat_palm", pole_char=(-0.5, 0.25, 1.0))
LEAD.hand(4120, "R", (pc.x + 0.03, pc.y + 0.06, pc.z - 0.07), (0, -0.15, 1), (1, 0, 0), pose="flat_palm", pole_char=(-0.5, 0.25, 1.0))
LEAD.arms_idle(4140, sides="R")
LEAD.spine(3975, flex=8, head=(10, 4)); LEAD.face(3975, smile=-0.5, brow=0.3); LEAD.face(4041, smile=-0.9, brow=1.0, jaw=0.4); LEAD.spine(4060, flex=10, head=(-12, 0))
LEAD.blink(f0, f1, seed=26)
vis_obj([pad_states[1]], 3985, 4040); vis_obj([pad_states[2]], 4041, L[29]); vis_obj([pad_msg_bad], 4041, L[25] - 1)
for g, pos_ in ((G1, Vector((100.9, -0.5))), (G2, Vector((102.5, -0.4)))):
    g.walk([G1P if g is G1 else G2P, pos_], f0 + 20, 3990, stride=0.6)
    g.stand(3996, pos_, yaw_to(pos_, LP)); g.arms_idle(3996)
S.frame_set(3990); bpy.context.view_layer.update()
ck(f0, (102.6, -1.6, 1.6), (101.3, -0.3, 1.4), 28)
ck(3945, (102.75, -0.4, 1.45), (101.75, 0.75, 1.3), 34)
ck(3970, (102.25, 0.25, 1.3), (PAD.x, PAD.y - 0.07, PAD.z), 40)
ck(4030, (102.15, 0.36, 1.32), (PAD.x, PAD.y - 0.07, PAD.z + 0.05), 45)
ck(4055, (102.95, 0.2, 1.66), (101.72, 0.82, 1.62), 30)
ck(4110, (103.0, 0.1, 1.66), (101.7, 0.75, 1.55), 30)
ck(f1, (102.9, -0.6, 1.62), (101.5, 0.2, 1.35), 30)

# ================================================================== S16  APP, LICENSE, PASSPORT  4144-4668
f0, f1 = L[25], L[29] - 1
LP2 = Vector((101.3, 0.0))
LEAD.walk([LP, LP2], f0, f0 + 22, stride=0.45, backward=True, arms=False)
LEAD.stand(f0 + 24, LP2, 220); LEAD.spine(f0, flex=10, head=(24, 0))
# POV staging (client note): over his right shoulder, looking down at his hands; every item readable.
# Grips: phone and license lie on the open palm/fingers (fingers underneath, thumb along the edge), tilted to his eyes;
# passport base in the left palm, right hand turns the cover (animated page turn). Props: Child Of the wrist (hold()).
POCKET = (-0.16, -0.1, 0.92)
def palm_up(f, s, p, pose="flat_palm"):
    sx = 1 if s == "L" else -1
    LEAD.hand(f, s, p, (0.12 * -sx, -1, 0.42), (0.1 * sx, 0.45, 1), pose=pose, pole_char=(sx * 0.55, 0.15, 0.95))
def card_up(f, p):      # thumb on the front of the card, fingers curled behind it (client note)
    LEAD.hand(f, "R", p, (0.35, -0.15, 0.92), (-0.12, 0.72, 0.68), pose="card_pinch", pole_char=(-0.55, 0.15, 1.0))
LEAD.hand(f0 + 5, "R", POCKET, (0, -0.2, -1), (1, 0, 0), pose="wrap_grip")
P_PHONE = (-0.07, -0.36, 1.12)
palm_up(4160, "R", P_PHONE); palm_up(4320, "R", (-0.07, -0.37, 1.13))
LEAD.hand(4335, "R", POCKET, (0, -0.2, -1), (1, 0, 0), pose="wrap_grip")
P_LIC = (-0.06, -0.36, 1.2)
card_up(4345, P_LIC); card_up(4480, (-0.06, -0.37, 1.21))
LEAD.hand(4492, "R", POCKET, (0, -0.2, -1), (1, 0, 0), pose="wrap_grip")
P_PAS = (0.02, -0.36, 1.12)
palm_up(4500, "L", P_PAS); palm_up(4640, "L", (0.02, -0.37, 1.13))
LEAD.arms_idle(f0 + 5, sides="L"); LEAD.arms_idle(4492 - 4, sides="L")
for f, hd, sm, br, jw in ((f0, (24, 0), -0.7, 0.6, 0.1), (4275, (26, -4), -0.9, 1.0, 0.45), (4330, (10, 20), -0.9, 0.8, 0.3), (4371, (24, 4), -0.8, 0.9, 0.3),
                          (4420, (26, 0), -1.0, 1.0, 0.5), (4506, (24, 0), -0.9, 1.0, 0.35), (4560, (26, -2), -1.0, 1.0, 0.6), (4650, (-12, 20), -0.8, 1.0, 0.4), (f1, (-14, 24), -0.8, 1.0, 0.4)):
    LEAD.spine(f, flex=8, head=hd); LEAD.face(f, smile=sm, brow=br, jaw=jw)
LEAD.blink(f0, f1, seed=27, every=(60, 110))
LEAD.stand(4642, LP2, 220); LEAD.stand(4664, LP2, 170)
G1.walk([Vector((100.9, -0.5)), Vector((100.25, -1.05))], 4150, 4180, stride=0.45); G1.stand(4184, (100.25, -1.05), yaw_to((100.25, -1.05), LP2)); G1.arms_idle(4184)
G2.walk([Vector((102.5, -0.4)), Vector((103.0, -0.65))], 4460, 4480, stride=0.3); G2.stand(4482, (103.0, -0.65), yaw_to((103.0, -0.65), LP2)); G2.arms_idle(4482)
G1.hand(4390, "R", (-0.1, -0.42, 1.3), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.hand(4470, "R", (-0.1, -0.42, 1.3), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.arms_idle(4500, sides="R")
lead_phone2, _ = device("Lead_phone2", 0.075, 0.155, 0.009, (0, 0, -40), (0, 0, 0), ui("bankapp_load.png"), strength=1.6)
screen_states(lead_phone2, "Lead_phone2_app", 0.075, 0.155, 0.009, [ui("bankapp_load.png"), ui("bankapp_bad.png")], [1, 4275], end=4328)
lic = box("License_card", (0.0856, 0.054, 0.0012), (0, 0, -40), m=M_WHITE, bevel=0.0)
lic_f = plane("License_face", 0.0856, 0.054, (0, 0, 0.0007), m=mat_img("LIC", ui("license.png"), 0.6, emissive=False)); lic_f.parent = lic
lic_b = plane("License_bad", 0.0856, 0.054, (0, 0, 0.0009), m=mat_img("LICBAD", ui("license_bad.png"), 1.2)); lic_b.parent = lic
M_PASS = mat("PassCover", (0.45, 0.08, 0.12), rough=0.5); M_CREAM = mat("PassInner", (0.93, 0.9, 0.82), rough=0.7)
pas = box("Passport", (0.125, 0.088, 0.004), (0, 0, -40), m=M_PASS, bevel=0.001)          # back cover + data page (in his left palm)
pas_p = plane("Passport_page", 0.12, 0.085, (0, 0, 0.0021), m=mat_img("PASS", ui("passport_page.png"), 0.8, emissive=False)); pas_p.parent = pas
pas_hinge = link(D.objects.new("Passport_hinge", None)); pas_hinge.parent = pas; pas_hinge.location = (-0.0625, 0, 0.0025)
pas_cov = box("Passport_cover", (0.125, 0.088, 0.0018), (0.0625, 0, 0.0009), m=M_PASS, bevel=0.0008); pas_cov.parent = pas_hinge
pas_cf = plane("Passport_cover_face", 0.12, 0.085, (0, 0, 0.001), m=mat_img("PASSC", ui("passport_cover.png"), 0.8, emissive=False)); pas_cf.parent = pas_cov
pas_ci = plane("Passport_cover_inner", 0.12, 0.085, (0, 0, -0.001), (0, 180, 0), m=M_CREAM); pas_ci.parent = pas_cov
pas_hinge.rotation_euler = (0, 0, 0); pas_hinge.keyframe_insert("rotation_euler", frame=4536)
pas_hinge.rotation_euler = (0, R_(-140), 0); pas_hinge.keyframe_insert("rotation_euler", frame=4572)   # v3: stays clear of his left forearm
el_l = el_ding.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
el_l.default_value = 0; el_l.keyframe_insert("default_value", frame=4640); el_l.default_value = 20; el_l.keyframe_insert("default_value", frame=4645)
FRONT = ((100.38, 1.1, 1.58), (101.28, 0.02, 1.38))
ck(4640, (101.0, -0.65, 1.62), (102.8, 3.0, 1.9), 28)
ck(f1, (101.05, -0.7, 1.58), (103.8, 5.0, 1.5), 28)

# ================================================================== S17  THE ELEVATOR: THE DOUBLE  4669-4948
f0, f1 = L[29], L[31] - 1
el_key(f0, False); el_key(f0 + 35, True); el_key(4950, True); el_key(5000, False)
DBL.vis(f0 - 10, END)
DBL.stand(f0 - 5, (EL.x, 6.85), 0); DBL.arms_idle(f0 - 5); DBL.spine(f0, flex=-2, head=(14, 0))
DP = Vector((102.6, 2.3))
DBL.walk([(EL.x, 6.85), (EL.x - 0.4, 4.6), DP], 4705, 4935, stride=0.72, lean=3)
DBL.stand(4940, DP, yaw_to(DP, (DESK.x, DESK.y))); DBL.arms_idle(4940)
DBL.face(f0, smile=0.35, brow=-0.1); DBL.spine(4800, flex=-2, head=(-4, 0)); DBL.blink(f0, L[37], seed=28, every=(150, 260))
LEAD.stand(f0, LP2, 160); LEAD.arms_side(f0)      # natural arms (the idle pole bent his right arm out behind his back)
for f, dr, pz in ((4745, 0.0, None), (4775, 0.0, 1.2), (4840, 0.0, 1.18), (4900, 0.0, None)):
    if pz is None: LEAD.arms_side(f)
    else:
        for s_, sx in (("L", 1), ("R", -1)):
            LEAD.hand(f, s_, (sx * 0.2, -0.3, pz), (sx * 0.1, -1, 0.35), (-sx * 0.3, -0.2, -1), pose="open_alarm", pole_char=(sx * 0.6, 0.2, 1.0))
LEAD.face(4700, smile=-0.6, brow=0.8, jaw=0.3); LEAD.face(4800, smile=-1.0, brow=1.0, jaw=0.8); LEAD.face(f1, smile=-1.0, brow=1.0, jaw=0.7)
LEAD.spine(4700, flex=-2, head=(-12, 18)); LEAD.spine(4800, flex=-4, head=(-8, 14)); LEAD.spine(f1, flex=-4, head=(-4, 26))
LEAD.blink(f0, f1, seed=29, every=(120, 200))
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6; cd.dof.focus_distance = 3.0
def focus(f, d):
    cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=f)
focus(f0, 2.5); focus(L[30], 2.5); focus(L[30] + 20, 4.6); focus(f1, 2.6)
ck(f0, (100.45, -1.75, 1.82), (104.4, 6.0, 1.45), 32)     # v3: further back over his shoulder (his head filled the frame)
ck(L[30], (100.55, -1.6, 1.8), (104.0, 5.2, 1.55), 36)
ck(4880, (100.55, 0.25, 1.56), (102.6, 2.45, 1.62), 32)
ck(f1, (100.5, 0.5, 1.55), (102.5, 2.35, 1.62), 34)

# ================================================================== S18  SAME VOICE / PRINTS / NAME -> VERIFIED  4949-5348
f0, f1 = L[31], L[36] - 1
EMP.sit(f0 - 30, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=6)
EMP.stand(f0 + 10, (DESK.x - 0.4, DESK.y + 1.35), 300); EMP.arms_idle(f0 + 10); EMP.face(f0 + 10, smile=0.8, brow=0.5)
DBL.stand(f0, DP, yaw_to(DP, (DESK.x - 0.4, DESK.y + 1.35)))
DBL.talk(f0 + 2, f0 + 40, amp=0.45, seed=31, base=dict(smile=0.4))
DBL.face(f0 + 45, smile=0.45, brow=0.0)
DN = Vector((PAD.x - 0.03, PAD.y + 0.55))
DBL.walk([DP, DN], 4975, 5000, stride=0.6)
DBL.stand(5002, DN, 0)
pcn = world_to_char(DBL, Vector((PAD.x, PAD.y + 0.07, PAD.z)))
DBL.hand(5004, "R", (pcn.x, pcn.y + 0.06, pcn.z + 0.02), (0, -1, 0.1), (1, 0, 0), pose="point", pole_char=(-0.5, 0.25, 1.1))
DBL.hand(5040, "R", (pcn.x, pcn.y + 0.06, pcn.z + 0.02), (0, -1, 0.1), (1, 0, 0), pose="point", pole_char=(-0.5, 0.25, 1.1))
DBL.arms_idle(5060, sides="R"); DBL.arms_idle(5002, sides="L")
vis_obj([pad_states_n[3], pad_msg_ok], 5007, 5150)
vis_obj([emp_mon_name[1]], 5088, L[37])
DBL.spine(5100, flex=-2, head=(-6, 0)); DBL.face(5160, smile=0.5, brow=0.1)
# floating icons mirror the contract rows onto the double
for icon, fa in (("icon_wave", f0), ("icon_print", 5007), ("icon_id", 5088)):
    ic = ICON[icon]
    ic.keyframe_insert("location", frame=fa - 1)
    S.frame_set(fa); bpy.context.view_layer.update()
    hw = DBL.obj.matrix_world @ DBL.R.PB["head"].head
    ic.location = hw + Vector((0.35 - 0.3 * ["icon_wave", "icon_print", "icon_id"].index(icon), -0.3, 0.38)); ic.rotation_euler = (R_(90), 0, 0)
    ic.keyframe_insert("location", frame=fa); ic.keyframe_insert("rotation_euler", frame=fa)
    vis_obj([ic], fa, 5233)
# G1 turns the scanner on him; green panel above his head
G1.stand(5150, (100.25, -1.05), yaw_to((100.25, -1.05), DN))
G1.hand(5160, "R", (-0.08, -0.45, 1.5), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.hand(5230, "R", (-0.08, -0.45, 1.5), (0, 0, 1), (1, 0, 0), pose="power_fist", pole_char=(-0.6, 0.2, 1.1))
G1.arms_idle(5260, sides="R")
S.frame_set(5234); bpy.context.view_layer.update()
hdd = DBL.obj.matrix_world @ DBL.R.PB["head"].head
panel_grn.location = hdd + Vector((-0.1, 0.25, 0.42)); panel_grn.rotation_euler = (Vector((100.6, 3.2, 1.75)) - panel_grn.location).to_track_quat('Z', 'Y').to_euler()
panel_grn.scale = (0.2, 0.2, 0.2); panel_grn.keyframe_insert("scale", frame=5234); panel_grn.scale = (1, 1, 1); panel_grn.keyframe_insert("scale", frame=5242)
vis_obj([panel_grn], 5234, f1)
LEAD.stand(f0, LP2, 160); LEAD.arms_side(f0)    # (no hand keys here made his arms drift out sideways: T-pose)
# protest: he reaches toward the double on "same name", palms open, then drops his arms as the scanner verifies the double
# v3: a natural point at the double - elbow bent, hand in front of his chest (the extended reach read as a T-pose)
for f, dx in ((5050, 0.0), (5090, 0.02), (5125, 0.0)):
    LEAD.hand(f, "R", (-0.16 + dx, -0.3, 1.14), (-0.25, -1, 0.1), (0.2, 0, -1), pose="point", pole_char=(-0.45, 0.25, 0.85))
    LEAD.hand(f, "L", (0.16, -0.18, 1.0), (0.1, -1, -0.3), (-0.3, 0, -1), pose="relaxed", pole_char=(0.45, 0.25, 0.85))
LEAD.arms_side(5175); LEAD.arms_side(5330)
for f, hd in ((f0, (-4, 30)), (4990, (-2, 50)), (5040, (-2, 30)), (5095, (-6, 70)), (5160, (-2, 40)), (5240, (-10, 34)), (f1, (-6, 38))):
    LEAD.spine(f, flex=-2, head=hd); LEAD.face(f, smile=-0.9, brow=1.0, jaw=0.35 + 0.2 * ((f // 50) % 2))
LEAD.blink(f0, f1, seed=30, every=(90, 150))
ck(f0, (100.55, 0.95, 1.65), (102.6, 2.3, 1.62), 30)
ck(5010, (100.2, 2.75, 1.6), (101.6, 1.4, 1.55), 30)     # v3: the double walks past at a distance (his suit filled the frame)
ck(5100, (100.4, 2.6, 1.5), (100.8, 1.6, 1.55), 30)
ck(5180, (100.4, 2.9, 1.65), (101.7, 1.6, 1.85), 28)
ck(5240, (100.6, 3.2, 1.75), (101.7, 1.45, 2.05), 28)
ck(f1, (100.8, 3.25, 1.7), (101.6, 1.3, 1.95), 30)
focus(f0, 2.0); focus(5100, 2.0); focus(5180, 2.1); focus(f1, 2.0)

# ================================================================== S19  DRAGGED AWAY  5349-5642
f0, f1 = L[36], L[37] - 1
door_key(f0, False); door_key(5520, True); door_key(5600, True); door_key(5636, False)
# the guards walk into their escort places (they used to glide there with planted feet)
G1.stand(5250, (100.25, -1.05), yaw_to((100.25, -1.05), (101.0, -0.8))); G2.stand(5250, (103.0, -0.65), yaw_to((103.0, -0.65), (102.3, 0.1)))
G1.walk([(100.25, -1.05), (100.75, -0.75), (101.3, -0.42)], 5256, 5304, stride=0.6)
G2.walk([(103.0, -0.65), (102.3, 0.75), (101.3, 0.42)], 5256, 5300, stride=0.6)     # passes behind LEAD (>= 0.42 m)
G2.turn(5302, 5326, (101.3, 0.42), yaw_to((102.3, 0.75), (101.3, 0.42)), yaw_to((101.3, 0.42), (108, 0)))
G1.stand(f0 - 40, (101.3, -0.42), yaw_to((101.3, -0.42), (108, 0))); G2.stand(5328, (101.3, 0.42), yaw_to((101.3, 0.42), (108, 0)))
LEAD.stand(f0 - 40, (101.3, 0.0), 270 + 25)
ESC = [(101.3, 0.0), (104.0, -0.05), (107.2, -0.1), (109.3, 0.0)]
LEAD.walk(ESC, f0, 5610, stride=0.55, backward=True, arms=False, lean=-2)
for g, off in ((G1, Vector((0.0, -0.42))), (G2, Vector((0.0, 0.42)))):
    g.walk([Vector(p) + off for p in ESC], f0, 5610, stride=0.62)
# guards' hands on him: G1 cups his left upper arm, G2 lays a flat palm on his back (followed per frame)
for f in range(f0, 5612, 3):
    S.frame_set(f); bpy.context.view_layer.update()
    ua = LEAD.obj.matrix_world @ LEAD.R.PB["upperarm02.L"].head
    bk = LEAD.obj.matrix_world @ LEAD.R.PB["spine03"].head
    fwd_l = Matrix.Rotation(R_(LEAD.yaw if False else 0), 3, 'Z') @ Vector((0, 0, 0))
    ry = LEAD.obj.matrix_world.to_3x3() @ LEAD.R.PB["root"].matrix.to_3x3() @ Vector((0, 1, 0))
    g1p = world_to_char(G1, ua + Vector((0, -0.07, -0.02)))
    G1.hand(f, "R", (g1p.x, g1p.y, g1p.z), (0, 1, -0.3), (0, 0, 1), pose="wrap_grip", pole_char=(-0.55, 0.2, 1.0))
    g2p = world_to_char(G2, bk + Vector((0, 0.15, 0.05)))
    G2.hand(f, "L", (g2p.x, g2p.y, g2p.z), (0, -0.2, 1), (0, 1, 0), pose="flat_palm", pole_char=(0.55, 0.2, 1.0))
for g in (G1, G2):
    g.arms_idle(5625)
# his arms follow his body along the escort path (keys computed from the evaluated root every 4 frames; computing them
# after walk() used the END of the path and bent his left arm 25-49 cm behind his back)
for f in range(f0, 5612, 4):
    LEAD.at_frame(f)
    LEAD.arms_side(f, sides="L", out=0.15)
    rz = 1.42 + 0.03 * math.sin(f / 23.0)
    LEAD.hand(f, "R", (-0.28, -0.55, rz), (-0.2, -1, 0.15), (0.2, 0, -1), pose="open_alarm", pole_char=(-0.7, 0.2, 1.2))
LEAD.talk(f0 + 10, 5600, amp=1.0, seed=33, base=dict(smile=-1.0, brow=1.0))
LEAD.spine(f0, flex=6, twist=10, head=(-6, 8)); LEAD.spine(5500, flex=8, twist=14, head=(-4, 10))
DBL.stand(f0, DN, 270 - 20); DBL.arms_idle(f0); DBL.face(f0, smile=0.25, brow=-0.2); DBL.spine(f0, head=(-2, -10))
DBL.spine(5500, head=(-2, -20))
EMP.face(f0, smile=0.5, brow=0.0)
ck(f0, (100.5, 2.7, 1.3), (102.0, 0.0, 1.42), 28)  # opens on the escort, DBL watching in the foreground
ck(5480, (100.5, 2.7, 1.25), (104.8, -0.1, 1.5), 30)
ck(f1, (100.4, 2.6, 1.4), (106.5, 0.0, 1.5), 32)
focus(f0, 2.6); focus(5480, 4.2); focus(f1, 6.0)

# ================================================================== S20  HE SIGNS ANOTHER CONTRACT  5643-5963
f0, f1 = L[37], L[39] - 1
for g in (G1, G2, LEAD):
    g.vis(1, f0 + 2) if g is not LEAD else None
DBL.stand(f0, DN, 270 - 30); DBL.spine(f0, head=(-2, -24)); DBL.face(f0, smile=0.3, brow=-0.1)
DBL.walk([DN, (DESK.x + 0.4, DESK.y + 1.55), (DESK.x, DESK.y + 1.12)], 5700, 5760, stride=0.55)
DBL.sit(5790, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=10)
desk_hands(DBL, 5795)
EMP.stand(f0, (DESK.x - 0.4, DESK.y + 1.35), 300)
TDROP = Vector((LV.x, LV.y + 0.52, DESK_TOP + 0.007))
NEWTAB = Vector((DESK.x + 0.3, DESK.y + 0.22, DESK_TOP + 0.007))   # within reach of EMP (side) and DBL (seated)
E2 = Vector((DESK.x + 1.2, DESK.y + 0.0))     # beside the desk's short side (desk x edge = DESK.x + 0.95)
EMP.walk([(DESK.x - 0.4, DESK.y + 1.35), (DESK.x + 0.9, DESK.y + 1.3), (DESK.x + 1.35, DESK.y + 0.8), E2], 5655, 5730, stride=0.55)
EMP.stand(5736, E2, yaw_to(E2, TDROP)); EMP.spine(5736, flex=24, head=(14, 0)); EMP.face(5736, smile=0.7, brow=0.3)
tab_key(5700, TDROP, (0, 0, 180)); tab_key(5752, TDROP, (0, 0, 180)); tab_key(5792, NEWTAB, (0, 0, 0))
EMP.arms_idle(5736)
for f in range(5744, 5800, 4):
    u = min(1.0, max(0.0, (f - 5752) / 40.0)); u = u * u * (3 - 2 * u)
    p_ = TDROP.lerp(NEWTAB, u) + Vector((0.12, 0, 0.03))
    pc_ = world_to_char(EMP, p_)
    EMP.hand(f, "R", (pc_.x, pc_.y + 0.05, pc_.z + 0.02), (0, -1, -0.3), (0, 0, -1), pose="flat_palm", pole_char=(-0.5, 0.2, DESK_TOP + 0.3))
EMP.arms_idle(5815, sides="R")
EMP.vis(1, END)
for nm, a_, b_ in (("licnew_0", 5765, 5874), ("licnew_1", 5875, 5919), ("licnew_2", 5920, f1)):
    vis_obj([TAB_SCR[nm]], a_, b_)
vis_obj([TAB_SCR["contract_4"]], 3211, 5764)
S.frame_set(5850); bpy.context.view_layer.update()
sp = tablet.matrix_world @ Vector((-0.02, -0.07, 0.006))
for f, dx in ((5830, -0.08), (5845, -0.07), (5862, 0.0), (5878, 0.07), (5895, 0.07)):
    p = world_to_char(DBL, sp + Vector((dx, 0, 0.03 if f in (5830, 5895) else 0.0)))
    DBL.hand(f, "R", (p.x, p.y + 0.05, p.z + 0.07), (0, -1, -0.8), (0, 0.4, -1), pose="point", pole_char=(-0.5, 0.1, DESK_TOP + 0.3))
desk_hands(DBL, 5915)
sig2 = sig.copy(); link(sig2); sig2.parent = tablet; sig2.data = sig.data.copy()
sig2.data.materials[0] = sig.data.materials[0].copy(); fd2 = sig2.data.materials[0].node_tree.nodes["FADE"].inputs[1]
fd2.default_value = 0; fd2.keyframe_insert("default_value", frame=5845); fd2.default_value = 1; fd2.keyframe_insert("default_value", frame=5878)
vis_obj([sig2], 5845, f1); vis_obj([sig], 652, L[13])
DBL.face(5900, smile=1.0, brow=0.3); DBL.spine(5900, flex=12, head=(14, 0))
ck(f0, (101.5, 0.0, 1.62), (101.7, 1.3, 1.7), 34)
ck(5700, (101.7, -1.1, 1.5), (101.4, 1.4, 1.6), 28)
ck(5790, (101.55, -1.15, 1.45), (DESK.x, DESK.y + 0.9, 1.15), 28)
ck(5860, (DESK.x + 0.55, DESK.y - 0.1, 1.2), (DESK.x, DESK.y + 0.45, 0.85), 32)
bpy.context.view_layer.update(); S.frame_set(5930); bpy.context.view_layer.update()
for _o in [TAB_SCR["licnew_2"]] + list(TAB_SCR["licnew_2"].children):      # close-up: screen emission 0.8 so the white page is not blown out
    for _m in _o.data.materials:
        for _n in _m.node_tree.nodes:
            if _n.type == 'EMISSION': _n.inputs[1].default_value = min(_n.inputs[1].default_value, 0.8)
lsM = TAB_SCR["licnew_2"].matrix_world; lsn = (lsM.to_3x3() @ Vector((0, 0, 1))).normalized()
ck(5925, lsM.translation + lsn * 0.55 + Vector((0.0, -0.1, 0)), lsM.translation, 34)
ck(f1, lsM.translation + lsn * 0.3 + Vector((0.0, -0.13, 0)), lsM.translation + Vector((0.03, -0.02, 0)), 34)   # v3: text upright (top-down view rolled it sideways)    # stops at 30 cm: the licence page stays readable (14 cm burned out white)
portal(L[39])

# ================================================================== S21  TO SOMEONE ELSE (LOOP)  5964-6113
f0, f1 = L[39], END
STR.vis(1, END)
# the booth stool fits LEAD (S1); for her (shorter legs) it is scaled to her height behind the portal flash at the cut
SEAT_S = 0.12 + 0.46 * 0.87   # seat 0.52 (her knee height 0.53)
stool.scale = (1.45,) * 3; stool.keyframe_insert("scale", frame=f0 - 3)
stool.scale = (0.87,) * 3; stool.keyframe_insert("scale", frame=f0 - 2)
set_interp(stool, 'CONSTANT', "scale")
STR.sit(f0 - 2, (0, 0), 0, SEAT_S + 0.06, flex=4); STR.knee_hands(f0 - 2, SEAT_S + 0.06)
for f, hd, sm, br, sq in ((f0, (-6, 14), 0.7, 0.4, 0.0), (6030, (-10, -10), 0.85, 0.5, 0.3), (6080, (-6, -30), 0.9, 0.6, 0.5), (f1, (-4, -32), 0.8, 0.5, 0.1)):
    STR.spine(f, flex=3, head=hd); STR.face(f, smile=sm, brow=br, squint=sq)
STR.blink(f0, f1, seed=40)
EMP.stand(f0 - 2, (emp_p.x, emp_p.y), emp_y); EMP.arms_idle(f0 - 2); EMP.spine(f0, flex=8, head=(10, 0)); EMP.face(f0, smile=0.4)
# one holo copy of LEAD's head drifts toward her (stops 30 cm in front of her face)
hl = HOLOS[0]
loop_h = link(D.objects.new("Holo_loop", None))
for ch in hl.children:
    o = link(D.objects.new(ch.name + "_loop", ch.data)); o.parent = loop_h; o.location = ch.location; o.visible_shadow = False
loop_h.location = (-1.3, -1.2, 1.75); loop_h.scale = (0.6, 0.6, 0.6); loop_h.rotation_euler = (0, 0, R_(140))
for k_ in ("location", "scale", "rotation_euler"): loop_h.keyframe_insert(k_, frame=f0 + 10)
STR_HEAD_Z = SEAT_S + 0.06 + 0.09 + (STR.head_h - STR.H.root_head.z) + 0.05
loop_h.location = (-0.58, -0.3, STR_HEAD_Z); loop_h.scale = (0.85, 0.85, 0.85); loop_h.rotation_euler = (0, 0, R_(126))  # beside her face (camera side), looking at her
for k_ in ("location", "scale", "rotation_euler"): loop_h.keyframe_insert(k_, frame=f1)
vis_obj([loop_h] + list(loop_h.children), f0 + 10, f1)
bpy.context.view_layer.update()
mon_scr2 = mon_b.children[0]
mM = mon_scr2.matrix_world; mn = (mM.to_3x3() @ Vector((0, 0, 1))).normalized()
mon_scr2.data.materials[0] = mat_img("SCR_licnew_2", ui("licnew_2.png"), 1.5) if False else mon_scr2.data.materials[0]
ck(f0, mM.translation + mn * 0.07, mM.translation, 30)
ck(f0 + 24, mM.translation + mn * 1.9 + Vector((0, 0, 0.1)), (0.1, -0.2, STR_HEAD_Z - 0.1), 30)
orbit(f0 + 40, f1, (-0.16, -0.1, STR_HEAD_Z), 1.5, 1.25, -40, -12, STR_HEAD_Z - 0.2, STR_HEAD_Z - 0.15, 30, 30, tz0=STR_HEAD_Z - 0.02, tz1=STR_HEAD_Z, step=10)

# ================================================================== props in hands (Child Of the wrist, placed from the hand frame)
def wrist_frame(actor, s, f):
    S.frame_set(f); bpy.context.view_layer.update()
    W = actor.obj.matrix_world @ actor.R.PB["wrist." + s].matrix
    B = actor.R.PB
    d = (actor.obj.matrix_world @ B["finger3-1." + s].head - actor.obj.matrix_world @ B["wrist." + s].head).normalized()
    a = (actor.obj.matrix_world @ B["finger2-1." + s].head - actor.obj.matrix_world @ B["finger5-1." + s].head).normalized()
    n = d.cross(a) if s == "L" else a.cross(d)
    return W, d, n.normalized(), a


def pov_cam(f):
    S.frame_set(f); bpy.context.view_layer.update()
    hd = LEAD.obj.matrix_world @ LEAD.R.PB["head"].head
    yw = LEAD.obj.matrix_world.to_3x3() @ LEAD.R.PB["root"].matrix.to_3x3()
    u = min(1.0, max(0.0, (f - 4580) / 32.0)); u = u * u * (3 - 2 * u)     # v3: backs off over his shoulder before the turn to the elevator
    return hd + yw @ Vector((-0.16 - 0.3 * u, 0.2 + 0.55 * u, 0.16 + 0.3 * u))
def grip_card(obj, actor, s, f0, f1, cam_pt, gap=0.003):
    """card pinched at its lower edge: thumb tip on the FRONT face, finger tips behind; card faces the camera.
    Placed from the measured finger bones at the grip frame, then Child Of the wrist."""
    S.frame_set(f0 + 2); bpy.context.view_layer.update()
    M = actor.obj.matrix_world; PB = actor.R.PB
    T = M @ PB["finger1-3." + s].tail
    F = M @ PB["finger2-3." + s].tail          # pinch: the card edge sits between thumb tip and index tip
    P = (T + F) * 0.5
    c = (Vector(cam_pt) - P).normalized()
    up = (Vector((0, 0, 1)) - c * c.z).normalized(); x = up.cross(c)
    # card plane just behind the thumb tip (thumb rests on the printed face), fingers behind the card
    plane_pt = (T + F) * 0.5      # card midway between thumb pad and index pad
    ctr = plane_pt + up * (0.027 - 0.008) - x * 0.018
    Mp = Matrix((x, up, c)).transposed().to_4x4(); Mp.translation = ctr
    W = M @ PB["wrist." + s].matrix
    k = obj.constraints.new('CHILD_OF'); k.target = actor.obj; k.subtarget = "wrist." + s; k.inverse_matrix = W.inverted()
    obj.parent = None; obj.matrix_basis = Mp
    vis_obj([obj] + list(obj.children), f0, f1)
    print("GRIP_CARD thumb-front %.3f fingers-behind %.3f" % ((T - plane_pt).dot(c), (F - plane_pt).dot(c)))
    return k
PH_OUT, LIC_OUT, PAS_OUT, PAS_FINGER = 0.05, 0.04, 0.045, 0.03
def hold(obj, actor, s, f0, f1, along=0.07, out=0.035, screen_out=True, roll=0.0, prev_parent=None, face_to=None, zaxis_a=False):
    """prop sits in the palm from f0..f1 (Child Of the wrist bone); hidden otherwise."""
    W, d, n, a = wrist_frame(actor, s, f0 + 2)
    p = W.translation + d * along + n * out
    z = (n if screen_out else -n)
    y = d
    x = y.cross(z)
    Mp = Matrix((x, y, z)).transposed().to_4x4(); Mp.translation = p
    if zaxis_a:
        z2 = a.normalized(); y2 = d - z2 * d.dot(z2); y2.normalize(); x2 = y2.cross(z2)
        Mp = Matrix((x2, y2, z2)).transposed().to_4x4(); Mp.translation = p
    if roll: Mp = Mp @ Matrix.Rotation(R_(roll), 4, 'Z')     # turn the printed face upright for the viewer
    if face_to is not None:      # printed face turned to a point (the POV camera), text up = world up
        z = (Vector(face_to) - p).normalized(); y = (Vector((0, 0, 1)) - z * z.z).normalized(); x = y.cross(z)
        Mp = Matrix((x, y, z)).transposed().to_4x4(); Mp.translation = p + z * 0.035 - x * 0.03   # in front of the fingers, photo clear of the hand
    c = obj.constraints.new('CHILD_OF'); c.target = actor.obj; c.subtarget = "wrist." + s
    c.inverse_matrix = W.inverted()
    obj.matrix_basis = Matrix.Identity(4)
    obj.parent = None
    obj.matrix_basis = Mp
    c.influence = 1.0
    vis_obj([obj] + list(obj.children), f0, f1)
    return c


hold(my_phone, LEAD, "R", 1236, L[7] + 30, along=0.075, out=0.022)
hold(gphone, G2, "L", 1530, L[8] - 1, along=0.075, out=0.022)
hold(duffel, DBL, "R", L[9] + 42, 1960, along=0.2, out=0.0, zaxis_a=True)   # v3: bag hangs from the hand (its axis stuck out of the palm)
hold(lead_phone2, LEAD, "R", 4160, 4322, along=0.07, out=PH_OUT, roll=90)
grip_card(lic, LEAD, "R", 4345, 4480, pov_cam(4347))
hold(pas, LEAD, "L", 4500, L[29] + 10, along=0.085, out=PAS_OUT, roll=90)
vis_obj([pas_hinge, pas_cov, pas_cf, pas_ci], 4500, L[29] + 10)
# right hand turns the passport cover: fingertips under the free edge, following it over the spine
S.frame_set(4520); bpy.context.view_layer.update()
for f in range(4520, 4554, 2):      # lifts the cover to vertical, lets go; the cover falls open by itself
    S.frame_set(min(f, 4572)); bpy.context.view_layer.update()
    edge = pas_cov.matrix_world @ Vector((0.0625, 0.0, -0.0009 - PAS_FINGER))
    up = (pas_cov.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    pe = world_to_char(LEAD, edge)
    LEAD.hand(f, "R", (pe.x - 0.07, pe.y + 0.09, pe.z - (-0.005 if 4544 <= f <= 4568 else 0.045)), (0.25, -1, 0.15), (0, 0, 1), pose="relaxed", pole_char=(-0.55, 0.2, 1.0))
LEAD.hand(4510, "R", (-0.12, -0.3, 1.02), (0.25, -1, 0.15), (0, 0, 1), pose="relaxed", pole_char=(-0.55, 0.2, 1.0))
LEAD.at_frame(4568); LEAD.arms_side(4568, sides="R"); LEAD.arms_side(4636, sides="R")
# POV camera: right-behind-above his head, aimed at the item in his hands (keys every 4 frames)
def item_at(f):
    if f <= 4330: return lead_phone2
    if f <= 4490: return lic
    return pas
LEAD.at_frame(4150); _hz = (LEAD.obj.matrix_world @ LEAD.R.PB["head"].head).z
ck(4144, LEAD.cw((-1.7, -0.9, _hz + 0.1)), LEAD.cw((0.0, -0.1, _hz - 0.2)), 30)     # opens wide on his right side (he steps back into place)
LEAD.at_frame(4168); ck(4168, LEAD.cw((-1.2, -0.5, _hz + 0.2)), LEAD.cw((0.0, -0.3, _hz - 0.4)), 32)
for f in [f_ for f_ in list(range(4180, 4613, 4)) + [4612] if not (4316 < f_ < 4352 or 4476 < f_ < 4506)]:   # no keys while the hand goes to the pocket
    S.frame_set(f); bpy.context.view_layer.update()
    hd = LEAD.obj.matrix_world @ LEAD.R.PB["head"].head
    yw = LEAD.obj.matrix_world.to_3x3() @ LEAD.R.PB["root"].matrix.to_3x3()
    cpos = pov_cam(f)
    tg = item_at(f).matrix_world.translation
    if 4492 < f < 4536: tg = tg + (pas.matrix_world.to_3x3() @ Vector((0.0, 0, 0)))
    if 4340 < f < 4492: tg = tg - Vector((0, 0, 0.025))      # keep the pinching fingers in frame
    ck(f, cpos, tg, 30 if 4340 < f < 4492 else (40 if f < 4492 else 36))
_c = pov_cam(4612); _yy = LEAD.obj.matrix_world.to_3x3() @ LEAD.R.PB["root"].matrix.to_3x3()
ck(4630, _c + _yy @ Vector((-0.25, 0.3, 0.1)), Vector((102.6, 3.0, 1.55)), 30)      # v3: from behind him, swing to the elevator
hold(scanner, G1, "R", 3672, 3840, along=0.06, out=0.03)
sc2 = scanner.copy(); link(sc2)
for ch in scanner.children:
    c2 = ch.copy(); link(c2); c2.parent = sc2
sc2.constraints.clear(); hold(sc2, G1, "R", 4385, 4498, along=0.06, out=0.03)
sc3 = scanner.copy(); link(sc3)
for ch in scanner.children:
    c3 = ch.copy(); link(c3); c3.parent = sc3
sc3.constraints.clear(); hold(sc3, G1, "R", 5155, 5255, along=0.06, out=0.03)
VSIGN.animation_data_clear()
W_, d_, n_, a_ = wrist_frame(STR, "L", L[10] + 2)
c_ = VSIGN.constraints.new('CHILD_OF'); c_.target = STR.obj; c_.subtarget = "wrist.L"; c_.inverse_matrix = W_.inverted()
VSIGN.parent = None
VSIGN.matrix_basis = Matrix.Translation(W_.translation + Vector((0, 0, 0.78))) @ Euler((R_(90), 0, R_(-30 + 0))).to_matrix().to_4x4()
vpole.location = (0, -0.6, 0.0)
vis_obj([VSIGN, vpole], L[10] - 4, L[11] - 1)
vis_obj([lic_b], 4400, 4480); vis_obj([lic_f], 4345, 4399)
# scan line sweeps the face 3700-3780
S.frame_set(3700); bpy.context.view_layer.update()
hz = LEAD.obj.matrix_world @ LEAD.R.PB["head"].head
fw = Matrix.Rotation(R_(318), 3, 'Z') @ Vector((0, -1, 0))
for f, dz in ((3700, 0.14), (3780, -0.08)):
    scan_line.location = hz + fw * 0.27 + Vector((0, 0, dz));     # v3: in front of his face with a gap
    scan_line.rotation_euler = (R_(90), 0, R_(318))
    scan_line.keyframe_insert("location", frame=f); scan_line.keyframe_insert("rotation_euler", frame=f)
vis_obj([scan_line], 3700, 3780)

# ================================================================== micro-motion: nobody is ever static
for a in A.values():
    ad_ = a.obj.animation_data
    if not ad_ or not ad_.action: continue
    for fc in iter_fcurves(ad_.action):
        dp = fc.data_path
        if dp.endswith('rotation_quaternion') and any(b in dp for b in ('"spine02"', '"spine04"', '"neck02"', '"head"')) and fc.array_index in (1, 3):
            m_ = fc.modifiers.new('NOISE'); m_.scale = 70.0 if '"head"' in dp else 110.0; m_.strength = 0.018 if '"head"' in dp else 0.012
            m_.phase = rnd.uniform(0, 100); m_.blend_in = 0
print("SHOTS_DONE")
