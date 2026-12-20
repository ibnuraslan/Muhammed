# exec'd by s02_film.py - shots 1-10.  Character space in Actor.hand: +x = the actor's left, -y = forward, z = up.
def orbit(f0, f1, c, r0, r1, th0, th1, z0, z1, lens0, lens1, tz0=None, tz1=None, step=10):
    c = Vector(c); tz0 = c.z if tz0 is None else tz0; tz1 = tz0 if tz1 is None else tz1
    fr = list(range(f0, f1, step)) + [f1]
    for f in fr:
        u = (f - f0) / max(1, f1 - f0); us = smooth(u) if step >= 10 else u
        th = R_(th0 + (th1 - th0) * u); r = r0 + (r1 - r0) * us
        ck(f, (c.x + r * math.sin(th), c.y - r * math.cos(th), z0 + (z1 - z0) * us), (c.x, c.y, tz0 + (tz1 - tz0) * us), lens0 + (lens1 - lens0) * us)


def screen_push(f0, f1, scr_obj, d0, d1=0.05, lens=35, up=0.0):
    """push straight at a screen plane (object whose local +Z is its normal) and fill the frame."""
    M = scr_obj.matrix_world; n = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); c = M.translation
    ck(f0, c + n * d0 + Vector((0, 0, up)), c, lens); ck(f1, c + n * d1, c, lens)


def face_noise_all():
    pass


bpy.context.view_layer.update()

# ================================================================== S1  BOOTH  1-328
SEAT = 0.12 + 0.46 * 1.45
f0, f1 = 1, L[2] - 1
LEAD.sit(f0, (0, 0), 0, SEAT, flex=4); LEAD.knee_hands(f0, SEAT)
for f, hd, sm, br, sq in ((1, (-6, 14), 0.7, 0.4, 0.0), (40, (-4, -18), 0.75, 0.3, 0.2), (70, (-8, -22), 0.6, 0.1, 0.7), (100, (-6, 22), 0.8, 0.4, 0.3),
                          (140, (-16, 8), 0.95, 0.6, 0.1), (190, (-12, -14), 0.85, 0.5, 0.4), (240, (-24, 4), 0.9, 0.7, 0.0), (290, (-28, -6), 0.8, 0.8, 0.0), (328, (-26, 0), 0.8, 0.8, 0.0)):
    LEAD.spine(f, flex=4 - (2 if f > 130 else 0), twist=hd[1] * 0.3, head=hd)
    LEAD.face(f, smile=sm, brow=br, squint=sq)
LEAD.sit(328, (0, 0), 0, SEAT, flex=2); LEAD.knee_hands(140, SEAT, pose="relaxed"); LEAD.knee_hands(328, SEAT)
LEAD.blink(f0, f1, seed=1)
# technician (EMP) at the control desk behind the monitor
mon_n = (mon_b.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
emp_p = mon_b.location - mon_n * 0.75; emp_y = yaw_to(emp_p, (0, 0))
EMP.stand(f0, (emp_p.x, emp_p.y), emp_y); EMP.arms_idle(f0, out=0.12)
EMP.spine(f0, flex=8, head=(10, 0)); EMP.spine(160, flex=10, head=(6, 12)); EMP.spine(328, flex=8, head=(10, -6))
EMP.face(f0, smile=0.3); EMP.blink(f0, f1, seed=3)
# flash cascade: one flash per camera, rolling round the ring
for i, fl in enumerate(BOOTH_FLASH):
    fa = 45 + (i * 5) % 180
    vis_obj([fl], fa, fa + 2)
for i, fl in enumerate(BOOTH_FLASH):  # loop shot flashes (S21)
    fa = L[39] + 40 + (i * 3) % 100
    vis_obj([fl], fa, fa + 2)
# holo copies of LEAD's head (rest mesh, holo shader)
S.frame_set(0); bpy.context.view_layer.update()
HOLO_M = mat_holo = D.materials.new("Holo"); HOLO_M.use_nodes = True; hn = HOLO_M.node_tree
for n_ in list(hn.nodes): hn.nodes.remove(n_)
ho = hn.nodes.new("ShaderNodeOutputMaterial"); he = hn.nodes.new("ShaderNodeEmission"); he.inputs[0].default_value = (0.25, 0.95, 1.0, 1); he.inputs[1].default_value = 2.5
lw = hn.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.3
ad = hn.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.25; hn.links.new(lw.outputs["Facing"], ad.inputs[0])
ht = hn.nodes.new("ShaderNodeBsdfTransparent"); hm = hn.nodes.new("ShaderNodeMixShader")
geo = hn.nodes.new("ShaderNodeNewGeometry"); inv = hn.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
hn.links.new(geo.outputs["Backfacing"], inv.inputs[1])
mfac = hn.nodes.new("ShaderNodeMath"); mfac.operation = 'MULTIPLY'; hn.links.new(ad.outputs[0], mfac.inputs[0]); hn.links.new(inv.outputs[0], mfac.inputs[1])
hn.links.new(mfac.outputs[0], hm.inputs[0]); hn.links.new(ht.outputs[0], hm.inputs[1]); hn.links.new(he.outputs[0], hm.inputs[2]); hn.links.new(hm.outputs[0], ho.inputs[0])
dg = bpy.context.evaluated_depsgraph_get()
head_parts = []
for o in LEAD.objs:
    if o.type == 'MESH' and (o.name.endswith(".body") or "short" in o.name or "eyebrow" in o.name or "high-poly" in o.name):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        import bmesh as _bm2
        bm = _bm2.new(); bm.from_mesh(me)
        hz0 = LEAD.head_h - 0.12 + 0.0
        _bm2.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hz0], context='VERTS')
        bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(HOLO_M)
        head_parts.append(me)
# head mesh is at the rest position of LEAD (parked); recentre on its own centre
HOLOS = []
for k in range(12):
    root = link(D.objects.new("Holo_%d" % k, None))
    for j, me in enumerate(head_parts):
        o = link(D.objects.new("Holo_%d_%d" % (k, j), me)); o.parent = root
        o.visible_shadow = False
    HOLOS.append(root)
c0 = Vector(PARK["LEAD"]) .to_3d(); c0.z = LEAD.head_h - 0.02
for k, root in enumerate(HOLOS):
    for ch in root.children: ch.location = -c0
    fa = 60 + k * 14
    ang = R_(150 + k * 30); rr = 0.85 + 0.12 * (k % 3); zz = 1.85 + 0.14 * (k % 3)
    root.rotation_euler = (0, 0, ang + R_(180))
    sp = cam_pts[(k * 3) % len(cam_pts)]
    root.location = (sp.x * 0.8, sp.y * 0.8 if sp.y > -0.5 else 0.6, max(1.8, sp.z * 0.8)); root.scale = (0.3, 0.3, 0.3)
    root.keyframe_insert("location", frame=fa); root.keyframe_insert("scale", frame=fa); root.keyframe_insert("rotation_euler", frame=fa)
    root.location = (rr * math.sin(ang), -rr * math.cos(ang), zz); root.scale = (0.85, 0.85, 0.85)
    root.keyframe_insert("location", frame=fa + 40); root.keyframe_insert("scale", frame=fa + 40)
    root.location = (rr * 1.15 * math.sin(ang + 0.3), -rr * 1.15 * math.cos(ang + 0.3), zz + 0.1)
    root.rotation_euler = (0, 0, ang + R_(180) + R_(40)); root.keyframe_insert("location", frame=L[2] + 2); root.keyframe_insert("rotation_euler", frame=L[2] + 2)
    vis_obj([root] + list(root.children), fa, L[2])
# camera: orbit at 25 deg/s (MCU low 3/4), rise to look down on the halo, then push into the control monitor
orbit(1, 240, (0, 0, 1.45), 1.25, 1.15, -38, 62, 1.3, 1.5, 30, 30, tz0=1.55, tz1=1.55)
orbit(240, 285, (0, 0, 1.45), 1.15, 1.25, 62, 95, 1.5, 1.75, 30, 28, tz0=1.55, tz1=1.6)
bpy.context.view_layer.update()
mon_scr = mon_b.children[0]
ck(f1, (0.95, 0.08, 1.68), (0, 0, 1.6), 32)     # v3: holds on LEAD under the halo into the cut (the screen push left an empty grey frame)
portal(L[2])

# ================================================================== S2  OFFICE: THE DEAL  329-712
f0, f1 = L[2], L[3] - 1
SEAT_O = 0.50   # chairs at 0.82 scale: cushion top 0.45 (knee height 0.52) + buttock depth
SEAT_E = 0.475  # EMP's chair at 0.74 scale: cushion 0.41 (EMP knee height 0.47); DBL also sits here in S20
EMP.sit(f0, (DESK.x, DESK.y + 1.02), 0, SEAT_E, feet_fwd=0.50, flex=6)
LEAD.sit(f0, (DESK.x + 0.15, DESK.y - 1.02), 180, SEAT_O, feet_fwd=0.56, flex=8)
def desk_hands(a, f, side_y=0, pose="relaxed", reach=0.0):
    for s in "LR":
        sx = 1 if s == "L" else -1
        a.hand(f, s, (sx * 0.2, -0.55 - reach, DESK_TOP + 0.07), (0, -1, 0.0), (0, 0, -1), pose="flat_palm" if pose == "relaxed" else pose, pole_char=(sx * 0.6, 0.2, DESK_TOP + 0.2))
desk_hands(EMP, f0, 1); desk_hands(LEAD, f0, -1)
# EMP pitches with open hands
for f, fl, hd, sm, br in ((f0, 6, (4, 0), 0.6, 0.3), (400, 10, (6, 8), 0.8, 0.5), (470, 12, (8, -4), 0.7, 0.4), (560, 8, (4, 6), 0.8, 0.5), (640, 10, (10, 0), 0.5, 0.2), (690, 8, (6, -4), 0.6, 0.8), (f1, 8, (6, 0), 0.7, 0.4)):
    EMP.spine(f, flex=fl, twist=hd[1] * 0.4, head=hd); EMP.face(f, smile=sm, brow=br)
for f, h in ((400, 0.22), (430, 0.28), (470, 0.2), (520, 0.26)):
    for s in "LR":
        sx = 1 if s == "L" else -1
        EMP.hand(f, s, (sx * (h + 0.05), -0.42, DESK_TOP + 0.16 + 0.04 * sx), (sx * 0.4, -1, 0.2), (-sx * 0.2, 0, 1), pose="open_alarm",
                 pole_char=(sx * 0.6, 0.15, DESK_TOP + 0.2))
EMP.hand(560, "R", (-0.12, -0.62, DESK_TOP + 0.09), (0, -1, -0.3), (0, 0, -1), pose="point", pole_char=(-0.6, 0.15, DESK_TOP + 0.25))
desk_hands(EMP, 600); desk_hands(EMP, f1)
EMP.talk(400, 640, amp=0.35, seed=4, base=dict(smile=0.7))
EMP.blink(f0, f1, seed=5)
# LEAD listens, grin grows, leans in, signs with a fingertip at 650-684, nods
for f, fl, hd, sm, br in ((f0, 8, (8, 0), 0.4, 0.3), (460, 12, (12, 6), 0.6, 0.5), (560, 14, (14, -4), 0.8, 0.6), (600, 16, (14, 0), 0.9, 0.7),
                          (650, 22, (26, 0), 0.7, 0.2), (690, 12, (2, 0), 1.0, 0.6), (700, 12, (14, 0), 1.0, 0.6), (f1, 10, (4, 0), 1.0, 0.5)):
    LEAD.spine(f, flex=fl, head=hd); LEAD.face(f, smile=sm, brow=br)
LEAD.blink(f0, f1, seed=6)
# tablet: on the stand, screen toward LEAD (states pitch_0..3)
S.frame_set(0)
tablet.location = (DESK.x + 0.05, DESK.y - 0.18, DESK_TOP + 0.1); tablet.rotation_euler = (R_(62), 0, 0)   # v3: screen upright for LEAD (was upside down)
tablet.keyframe_insert("location", frame=1); tablet.keyframe_insert("rotation_euler", frame=1)
for nm, a_, b_ in (("pitch_0", f0, 559), ("pitch_1", 560, 599), ("pitch_2", 600, 639), ("pitch_3", 640, f1)):
    vis_obj([TAB_SCR[nm]], a_, b_)
vis_obj([sig], 652, f1)
sm_ = sig.data.materials[0]; fade = sm_.node_tree.nodes["FADE"].inputs[1]
fade.default_value = 0.0; fade.keyframe_insert("default_value", frame=651); fade.default_value = 1.0; fade.keyframe_insert("default_value", frame=684)
bpy.context.view_layer.update()
tab_pt = tablet.matrix_world @ Vector((-0.02, -0.07, 0.01))
lp = LEAD.rig_to_char = None
def world_to_char(a, p):
    d = Vector(p) - Vector((a.pos.x, a.pos.y, 0))
    return Matrix.Rotation(-R_(a.yaw), 3, 'Z') @ d
for f, dx in ((640, -0.12), (652, -0.08), (668, 0.0), (684, 0.07), (700, 0.07)):
    p = world_to_char(LEAD, tab_pt + Vector((dx, 0, 0.02 if f in (640, 700) else 0.0)))
    LEAD.hand(f, "R", (p.x, p.y + 0.05, p.z + 0.11), (0, -1, -0.8), (0, 0.4, -1), pose="point", pole_char=(-0.5, 0.1, DESK_TOP + 0.3))
desk_hands(LEAD, 625); desk_hands(LEAD, f1, -1)
p_ = world_to_char(LEAD, tab_pt + Vector((-0.14, -0.06, 0.0)))   # lift the hand off the desk on its way to the tablet
LEAD.hand(632, "R", (p_.x, p_.y + 0.05, DESK_TOP + 0.16), (0, -1, -0.4), (0, 0.2, -1), pose="flat_palm", pole_char=(-0.5, 0.1, DESK_TOP + 0.3))
LEAD.hand(f1, "R", (-0.2, -0.55, DESK_TOP + 0.07), (0, -1, 0.0), (0, 0, -1), pose="flat_palm", pole_char=(-0.6, 0.2, DESK_TOP + 0.2))
# camera: pull out of the portal monitor -> over EMP's shoulder onto LEAD -> arc to a 3/4 two-shot -> push into the tablet
pm_scr = PORTAL_MON.children[0]; bpy.context.view_layer.update()
pmM = pm_scr.matrix_world; pn = (pmM.to_3x3() @ Vector((0, 0, 1))).normalized()
ck(f0, (DESK.x - 1.7, DESK.y + 2.7, 1.95), (DESK.x + 0.1, DESK.y - 0.6, 1.1), 28)     # v3: opens on the whole deal (both men at the desk)
ck(430, (DESK.x - 0.75, DESK.y + 1.6, 1.78), (DESK.x + 0.15, DESK.y - 1.0, 1.15), 32)
ck(520, (DESK.x + 1.9, DESK.y + 0.15, 1.35), (DESK.x + 0.1, DESK.y - 0.7, 1.05), 26)
ck(600, (DESK.x + 1.25, DESK.y + 0.65, 1.3), (DESK.x + 0.15, DESK.y - 0.85, 1.1), 30)
ck(625, (DESK.x + 1.05, DESK.y + 0.2, 1.42), (DESK.x + 0.15, DESK.y - 0.8, 1.12), 30)   # v3: his face and hands (the top-down view read as an arm and knee)
ck(650, (DESK.x + 0.85, DESK.y - 0.3, 1.32), (DESK.x + 0.05, DESK.y - 0.2, 0.86), 35)   # his LEFT side: the pointing right arm stays out of the lens
bpy.context.view_layer.update()
tsM = TAB_SCR["pitch_3"].matrix_world; tn = (tsM.to_3x3() @ Vector((0, 0, 1))).normalized()
ck(690, tsM.translation + tn * 0.45 + Vector((-0.16, 0, 0.08)), tsM.translation, 35)
ck(f1, tsM.translation + tn * 0.14, tsM.translation + Vector((-0.05, 0, 0)), 35)
portal(L[3])

# ================================================================== S3  STREET: BILLBOARD  713-890
f0, f1 = L[3], L[4] - 1
LEAD.vis(1, END)
walk_end = 790
LEAD.walk([(203.8, 1.3), (208.3, 1.3)], f0, walk_end, stride=0.78)
by = yaw_to((208.3, 1.3), (BB.x, BB.y))
LEAD.stand(walk_end + 8, (208.3, 1.3), 120); LEAD.arms_idle(walk_end + 8)
LEAD.stand(830, (208.3, 1.3), 140); LEAD.stand(f1, (208.3, 1.3), 140)
LEAD.spine(walk_end, flex=4, head=(0, 0)); LEAD.spine(800, flex=-4, twist=10, head=(-22, 20))
LEAD.spine(840, flex=-6, twist=12, head=(-30, 16)); LEAD.spine(f1, flex=-5, twist=8, head=(-26, 10))
LEAD.face(f0, smile=0.4); LEAD.face(796, smile=0.2, brow=1.0, jaw=0.5); LEAD.face(830, smile=1.0, brow=0.6, jaw=0.35); LEAD.face(f1, smile=1.0, brow=0.5, jaw=0.2)
# point at the billboard (index out, below head height), laugh
LEAD.hand(812, "R", (-0.34, -0.32, 1.42), (-0.35, -0.6, 0.7), (0.6, 0, 0.2), pose="point", pole_char=(-0.7, 0.3, 1.1))
LEAD.hand(f1, "R", (-0.35, -0.30, 1.45), (-0.35, -0.6, 0.72), (0.6, 0, 0.2), pose="point", pole_char=(-0.7, 0.3, 1.1))
LEAD.hand(812, "L", (0.25, -0.05, 0.98), (0, -0.2, -1), (-1, 0, 0), pose="relaxed")
LEAD.blink(f0, f1, seed=7)
# camera: from the billboard eyes, pull back and crane down to a low wide with LEAD under his giant face
bbn = Vector((0, -1, 0))
ck(f0, BB + Vector((-0.9, -9.5, -1.6)), BB + Vector((-0.8, 0, -1.4)), 24)     # v3: opens on the whole billboard over the street (no half-ad frame)
ck(f0 + 50, BB + Vector((-0.6, -9.0, -1.6)), BB + Vector((-0.6, 0, -1.8)), 24)
ck(800, (210.8, -4.8, 0.55), (209.3, 1.2, 3.6), 22)
ck(f1 - 8, (212.4, -3.2, 0.85), (209.4, 1.3, 3.1), 25)

# ================================================================== S4  ARCADE WINDOW  891-1031
f0, f1 = L[4], L[5] - 1
LEAD.walk([(208.3, 1.3), (211.0, 2.75)], f0 + 4, 960, stride=0.7)
LEAD.stand(976, (211.0, 2.75), 172); LEAD.arms_idle(968)   # the turn becomes two small steps in s04_step_fix
LEAD.spine(968, flex=-2, head=(-4, 0)); LEAD.face(f0, smile=0.8, brow=0.5); LEAD.face(970, smile=1.0, brow=1.0, jaw=0.3)
# mimics the game hero's victory pose: right fist up to the side of his head (hand clear of the head), left fist at hip
LEAD.hand(990, "R", (-0.42, -0.12, 1.62), (0, -0.2, 1), (0, -1, 0), pose="power_fist", pole_char=(-0.8, 0.2, 1.2))
LEAD.hand(990, "L", (0.26, -0.12, 1.0), (0, -0.4, -1), (-1, 0, 0), pose="power_fist")
LEAD.hand(1012, "R", (-0.44, -0.10, 1.66), (0, -0.2, 1), (0, -1, 0), pose="power_fist", pole_char=(-0.8, 0.2, 1.2))
LEAD.spine(1000, flex=-3, side=-4, head=(-6, -10)); LEAD.face(1000, smile=1.0, brow=0.6, jaw=0.45)
LEAD.blink(f0, f1, seed=8)
# camera: whip right from the billboard wide to the arcade window, then a lateral slide
ck(f0 + 2, (211.6, -4.0, 0.6), (213.0, 1.6, 2.0), 22)
ck(f0 + 14, (210.3, -2.0, 1.35), (208.6, 1.6, 1.35), 26)     # v3: on LEAD as he walks in (he was cut off at the left edge)
ck(940, (211.2, -1.4, 1.4), (210.5, 2.6, 1.4), 28)
ck(975, (212.6, -0.4, 1.45), (211.0, 3.0, 1.45), 30)
ck(1016, (212.9, -0.3, 1.4), (211.3, 3.0, 1.45), 30)
ck(f1, (213.4, -0.4, 1.4), (212.3, 2.85, 1.4), 28)     # v3: follows him as he walks off

# ================================================================== S5  CAFE: FRIEND'S PHONE  1032-1265
f0, f1 = L[5], L[6] - 1
LEAD.walk([(211.0, 2.75), (215.0, 2.9), (219.5, 2.3)], 1016, 1120, stride=0.85)   # leaves the window at the end of S4: 8.5 m in 104 frames (was a 7 m/s sprint)
LEAD.stand(1136, (219.5, 2.3), 0); LEAD.arms_idle(1128)
# leans in over the table toward the propped phone; laughs; points at it
LEAD.stand(1160, (219.5, 2.3), 0, crouch=0.06, flex=12)
LEAD.spine(1160, flex=22, head=(16, -6)); LEAD.face(1140, smile=0.6, brow=0.9, jaw=0.4); LEAD.face(1165, smile=1.0, brow=0.5, jaw=0.55)
LEAD.hand(1170, "L", (0.18, -0.48, 0.95), (0, -1, -0.5), (0, 0, -1), pose="point", pole_char=(0.6, 0.2, 1.2))
LEAD.hand(1170, "R", (-0.25, -0.30, 0.86), (0, -0.4, -1), (1, 0, 0), pose="relaxed")
LEAD.spine(1200, flex=4, head=(-10, 8)); LEAD.face(1200, smile=1.0, brow=0.5, jaw=0.6); LEAD.stand(1200, (219.5, 2.3), 0, flex=2)
LEAD.arms_idle(1205)
# pulls out his own phone (right hand to the front pocket, then up)
LEAD.hand(1225, "R", (-0.16, -0.1, 0.92), (0, -0.2, -1), (1, 0, 0), pose="wrap_grip")
LEAD.hand(1255, "R", (-0.12, -0.36, 1.22), (0.1, -0.4, 1), (0, -1, 0.2), pose="wrap_grip", pole_char=(-0.5, 0.25, 1.0))
LEAD.spine(1255, flex=6, head=(18, 0)); LEAD.face(1255, smile=0.8, brow=0.5)
LEAD.blink(f0, f1, seed=9)
cph = cafe_phone
ck(f0 + 2, (213.6, -0.8, 1.45), (212.4, 2.85, 1.4), 28)
ck(1050, (214.2, -0.7, 1.45), (213.6, 2.85, 1.35), 26)
ck(1070, (215.6, -0.9, 1.45), (215.4, 2.8, 1.3), 24)
ck(1100, (218.3, 0.0, 1.55), (219.4, 2.3, 1.3), 30)     # wide while he arrives (he stays >= 1.5 m from the lens)
ck(1110, (219.85, 0.5, 1.28), (219.5, 2.05, 1.3), 24)       # v3: across the cafe table, wide enough for his face and the phone
ck(1138, (219.8, 0.62, 1.28), (219.5, 2.05, 1.32), 25)
ck(1144, (219.85, 0.6, 1.35), (219.5, 2.2, 1.42), 26)
ck(1158, (220.25, 0.75, 1.42), (219.5, 2.25, 1.45), 32)     # up to his face as he reacts
ck(1180, (220.1, 0.55, 1.5), (219.5, 2.2, 1.4), 32)
ck(1215, (220.5, 0.3, 1.5), (219.5, 2.3, 1.45), 30)      # head stays in frame (director note f1229)
ck(f1, (220.1, 0.95, 1.58), (219.45, 2.25, 1.42), 32)
# LEAD's phone: appears in his right hand at 1235 (pocket), held to the end of S6
my_phone, _ = device("Lead_phone", 0.075, 0.155, 0.009, (0, 0, -40), (0, 0, 0), ui("pay_00.png"), strength=1.6)
pay = screen_states(my_phone, "Lead_phone_pay", 0.075, 0.155, 0.009, [ui("pay_%02d.png" % i) for i in range(12)], [1] + [L[6] + 6 * i for i in range(1, 12)], end=L[7] + 30)
vis_obj([my_phone] + list(my_phone.children), 1236, L[7] + 40)

# ================================================================== S6  THE MONEY  1266-1398
f0, f1 = L[6], L[7] - 1
LEAD.hand(f0, "R", (-0.12, -0.38, 1.25), (0.1, -0.4, 1), (0, -1, 0.2), pose="wrap_grip", pole_char=(-0.5, 0.25, 1.0))
LEAD.spine(f0, flex=8, head=(22, 0)); LEAD.face(f0, smile=0.9, brow=0.8, jaw=0.2)
LEAD.face(1320, smile=1.0, brow=1.0, jaw=0.55)
# celebration: crouch and rise, left fist pump, phone raised (below head height)
LEAD.stand(1325, (219.5, 2.3), 0, crouch=0.08, flex=6); LEAD.stand(1345, (219.5, 2.3), 0, crouch=-0.01, flex=-4)
LEAD.stand(1370, (219.5, 2.3), 0, crouch=0.06, flex=4); LEAD.stand(f1, (219.5, 2.3), 0, flex=0)
LEAD.hand(1330, "L", (0.22, -0.25, 1.05), (0, -0.2, 1), (-1, 0, 0), pose="power_fist", pole_char=(0.6, 0.2, 0.9))
LEAD.hand(1348, "L", (0.30, -0.22, 1.55), (0, -0.2, 1), (0, -1, 0), pose="power_fist", pole_char=(0.7, 0.2, 1.2))
LEAD.hand(1372, "L", (0.24, -0.25, 1.12), (0, -0.2, 1), (-1, 0, 0), pose="power_fist", pole_char=(0.6, 0.2, 0.9))
LEAD.arms_idle(f1, sides="L")
LEAD.hand(1348, "R", (-0.22, -0.32, 1.42), (0.1, -0.4, 1), (0.3, -1, 0.2), pose="wrap_grip", pole_char=(-0.6, 0.25, 1.1))
LEAD.hand(f1, "R", (-0.14, -0.34, 1.2), (0.1, -0.4, 1), (0, -1, 0.2), pose="wrap_grip", pole_char=(-0.5, 0.25, 1.0))
LEAD.spine(1348, flex=-8, head=(-14, -6)); LEAD.spine(f1, flex=4, head=(8, 0))
LEAD.face(f1, smile=1.0, brow=0.4, jaw=0.1); LEAD.blink(f0, f1, seed=10)
# camera: over-the-shoulder macro on the counter, then a 150 deg orbit with the celebration
orbit(f0, f1, (219.5, 2.3, 1.4), 1.6, 1.5, 55, -30, 1.6, 1.5, 28, 28, tz0=1.45, tz1=1.5)     # v3: from his front-right (it opened on his back)

# ================================================================== S7  MORNING: "THIEF"  1399-1655
f0, f1 = L[7], L[8] - 1
sun_key(f0, 42, 35, 2.6); sun_key(f0 + 60, 55, -25, 3.4)
LEAD.stand(f0, (219.5, 2.3), 0); LEAD.arms_idle(f0 + 20); LEAD.face(f0, smile=0.8, brow=0.3)
vis_obj([my_phone] + list(my_phone.children), 1236, f0 + 30)
LEAD.hand(f0 + 30, "R", (-0.14, -0.1, 0.95), (0, -0.2, -1), (1, 0, 0), pose="relaxed")
# the street man (G2, back to camera, soft) walks up, raises his phone, points: stops 1.0 m short
G2.vis(f0 - 10, f1)
G2.walk([(226.0, 1.6), (220.55, 2.05)], f0 - 10, 1500, stride=0.74)
gy = yaw_to((220.55, 2.05), (219.5, 2.3))
G2.stand(1510, (220.55, 2.05), gy); G2.arms_idle(1510)
G2.hand(1540, "L", (0.16, -0.42, 1.42), (0, -0.3, 1), (0, -1, 0), pose="wrap_grip", pole_char=(0.6, 0.2, 1.0))
G2.hand(1575, "R", (-0.18, -0.55, 1.38), (0, -1, 0.1), (1, 0, 0), pose="point", pole_char=(-0.6, 0.2, 1.1))
G2.hand(1600, "R", (-0.16, -0.62, 1.40), (0, -1, 0.1), (1, 0, 0), pose="point", pole_char=(-0.6, 0.2, 1.1))
G2.spine(1540, flex=6, head=(0, 0)); G2.spine(1600, flex=12, head=(-4, 4)); G2.spine(f1, flex=10, head=(-2, 0))
G2.face(1540, smile=-0.6, brow=-1.0, jaw=0.5); G2.talk(1550, 1640, amp=0.7, seed=11, base=dict(smile=-0.6, brow=-1.0))
gphone, _ = device("Street_phone", 0.075, 0.155, 0.009, (0, 0, -40), (0, 0, 0), ui("phone_clip.png"), strength=1.6)
vis_obj([gphone] + list(gphone.children), 1530, f1)
# LEAD: smile collapses, steps back, palms up
LEAD.face(1520, smile=0.3, brow=0.4); LEAD.face(1600, smile=-0.6, brow=-0.6, jaw=0.25); LEAD.face(1630, smile=-0.8, brow=0.8, jaw=0.35)
LEAD.stand(1500, (219.5, 2.3), 0); LEAD.stand(1520, (219.5, 2.3), 60); LEAD.spine(1560, flex=2, head=(0, 8)); LEAD.spine(1610, flex=-6, head=(-4, 8))
LEAD.walk([(219.5, 2.3), (219.12, 2.42)], 1602, 1630, stride=0.4, backward=True, arms=False, yaw_fn=lambda f: 70)
for s in "LR":
    sx = 1 if s == "L" else -1
    LEAD.hand(1625, s, (sx * 0.3, -0.28, 1.12), (0, -0.3, 1), (0, -1, 0.4), pose="open_alarm", pole_char=(sx * 0.7, 0.2, 0.9))
LEAD.hand(f1, "L", (0.32, -0.3, 1.15), (0, -0.3, 1), (0, -1, 0.4), pose="open_alarm", pole_char=(0.7, 0.2, 0.9))
LEAD.hand(f1, "R", (-0.32, -0.3, 1.15), (0, -0.3, 1), (0, -1, 0.4), pose="open_alarm", pole_char=(-0.7, 0.2, 0.9))
LEAD.blink(f0, f1, seed=12); G2.blink(f0, f1, seed=13)
ck(f0, (220.4, 0.6, 1.5), (219.5, 2.3, 1.35), 30)
ck(1480, (222.2, 0.9, 1.0), (220.2, 2.2, 1.35), 26)
ck(1560, (221.0, 0.75, 1.1), (219.5, 2.3, 1.55), 30)
ck(1610, (220.6, 1.05, 1.45), (219.5, 2.35, 1.62), 38)
# rise up the facade toward the apartment window (sky grades to dusk) -> portal
ck(f1 - 20, (220.7, 0.95, 1.5), (219.5, 2.35, 1.6), 34)     # v3: stays on LEAD into the cut (it panned up an empty facade)
ck(f1, (220.6, 1.1, 1.55), (219.5, 2.35, 1.62), 36)
night_key(f1 - 40, 0.0); night_key(f1, 1.0)
portal(L[8])
sun_key(L[8], 68, 95, 0.0)

# ================================================================== S8  NIGHT: SEARCHING  1656-1809  (apartment, window on the south wall)
f0, f1 = L[8], L[9] - 1
SOFA_H = 0.49   # cushion top 0.43 + buttock depth
LEAD.sit(f0, (300.0, 1.95), 0, SOFA_H, feet_fwd=0.56, flex=24)
def typing(a, fa, fb, seed=1):
    rr = random.Random(seed)
    for f in range(fa, fb, 8):
        for s in "LR":
            sx = 1 if s == "L" else -1
            p = world_to_char(a, Vector((LAP.x + sx * 0.08 + rr.uniform(-0.02, 0.02), LAP.y - 0.06, LAP.z + 0.075 + rr.uniform(0, 0.015))))
            a.hand(f, s, (p.x, p.y, p.z), (0, -1, -0.45), (0, 0, -1), pose="relaxed", pole_char=(sx * 0.5, 0.1, 0.6))
typing(LEAD, f0, f1 + 2, seed=3)
for f, hd, br in ((f0, (24, 0), -0.4), (1700, (26, 6), -0.6), (1750, (28, -4), -0.8), (f1, (30, 0), -0.9)):
    LEAD.spine(f, flex=24, head=hd); LEAD.face(f, smile=-0.3, brow=br, squint=0.3)
LEAD.blink(f0, f1, seed=14)
# laptop screen: search UI; result thumbnails pop in (ads first, then CCTV frames)
bpy.context.view_layer.update()
LSM = LAP_SCR.matrix_world
THUMBS = []
for k in range(8):
    i, j = k % 4, k // 4
    img = ui("ad_thumb_%d.png" % k) if k < 4 else ui("cctv_%d.png" % (k - 4))
    p_ = plane("Lap_thumb%d" % k, 0.062, 0.04, (-0.105 + i * 0.07, 0.01 - j * 0.05, 0.001), m=mat_img("SCR_thumb%d" % k, img, 1.5))
    p_.parent = LAP_SCR; THUMBS.append(p_)
    vis_obj([p_], f0 + 40 + k * 8, L[10] - 1)
vis_obj([LAP_SCR], 1, L[10] - 1)
# camera: through the window -> over the shoulder -> push into the CCTV thumbnail (k=5)
ck(f0, (300.45, -3.1, 1.62), (300.0, 1.5, 1.05), 30)
ck(1700, (300.4, -1.5, 1.45), (300.0, 1.5, 0.95), 30)
ck(1740, (301.2, 1.05, 1.3), (300.05, 1.5, 0.9), 30)
ck(1775, (301.2, 1.0, 1.25), (300.05, 1.35, 0.8), 32)
bpy.context.view_layer.update()
tM = THUMBS[5].matrix_world; tn5 = (tM.to_3x3() @ Vector((0, 0, 1))).normalized()
ck(f1, (301.05, 1.05, 1.15), (300.05, 1.25, 0.68), 40)
portal(L[9])

# ================================================================== S9  CLIPS  1810-2161: CCTV bank robbery, then a phone video of a rally
f0, f1 = L[9], L[11] - 1
night_key(f0 - 1, 1.0); night_key(f0, 0.0)
DBL.vis(f0 - 10, L[11] + 2)
DBL.stand(f0, (399.0, 2.7), 180); DBL.arms_idle(f0)
DBL.spine(f0, flex=10, head=(10, 0))
for s in "LR":
    sx = 1 if s == "L" else -1
    DBL.hand(f0 + 10, s, (sx * 0.18, -0.45, 1.16), (0, -1, -0.3), (0, 0, -1), pose="wrap_grip", pole_char=(sx * 0.6, 0.2, 1.2))
    DBL.hand(f0 + 40, s, (sx * 0.30, -0.30, 1.16), (0, -1, -0.3), (0, 0, -1), pose="wrap_grip", pole_char=(sx * 0.6, 0.2, 1.2))
DBL.walk([(399.0, 2.7), (401.2, 0.2), (402.6, -1.9)], 1860, 1930, stride=0.95, lean=10)
FREEZE = 1932
DBL.stand(FREEZE, (402.6, -1.9), 140); DBL.arms_idle(FREEZE); DBL.spine(FREEZE, flex=4, head=(-12, -25))
DBL.face(f0, smile=0.0, brow=-0.6); DBL.face(FREEZE, smile=0.0, brow=-0.4)
duf_w = (399.3, 3.12, 1.22)   # on the counter edge within his reach; he grabs it at 1842-1851 (overrides the f0+40 key) (hold() from 1853)
duffel.location = duf_w; duffel.keyframe_insert("location", frame=1); duffel.keyframe_insert("location", frame=f0)
vis_obj([duffel, strap], f0, 1960)
_pp, _yy = DBL.pos, DBL.yaw; DBL.pos = Vector((399.0, 2.7, 0.0)); DBL.yaw = 180   # where he stands at the counter
_dc = world_to_char(DBL, Vector(duf_w) + Vector((0, 0, 0.17)))
DBL.hand(1842, "R", (_dc.x, _dc.y, _dc.z), (0, 0.2, -1), (0, 1, 0), pose="wrap_grip", pole_char=(-0.6, 0.2, 1.2))
DBL.hand(1851, "R", (_dc.x, _dc.y, _dc.z + 0.02), (0, 0.2, -1), (0, 1, 0), pose="wrap_grip", pole_char=(-0.6, 0.2, 1.2))
DBL.pos, DBL.yaw = _pp, _yy
for k in range(6):
    c_ = D.objects["Cash%d" % k]; vis_obj([c_], 1, f0 + 12 + 5 * k)
# CCTV high-corner camera, slight push; freeze with a red MATCH box
ck(f0, (405.4, -4.4, 3.35), (399.5, 2.6, 1.0), 16)
ck(FREEZE, (405.2, -4.2, 3.3), (402.6, -1.9, 1.65), 20)
ck(1960, (405.1, -4.1, 3.28), (402.6, -1.9, 1.7), 34)
overlay("cctv", ui("ov_cctv.png"), f0, 1960, 16)
ov_m = overlay("match", ui("ov_match.png"), FREEZE + 2, 1960, 34, dist=0.29, scale=0.3, offset=(-0.02, 0.07))
# tab swipe -> rally phone video (portal)
portal(L[10])
f0r = L[10]
STR.vis(f0r - 10, f1 + 5); G1.vis(f0r - 10, f1 + 5)
STR.stand(f0r, (501.2, 4.2), -30); STR.spine(f0r, flex=-2, head=(-6, 0))
VSIGN.location = (0, 0, -30); VSIGN.keyframe_insert("location", frame=1)
for s, dz in (("L", 0.0), ("R", -0.25)):
    sx = 1 if s == "L" else -1
    STR.hand(f0r, s, (-0.17, -0.28, 1.0 + dz * 0.6), (0, 0, 1), (sx * -1, 0, 0), pose="wrap_grip", pole_char=(sx * 0.6, 0.2, 0.8))   # pole at her right side, clear of her face
STR.face(f0r, smile=0.3, brow=0.2); STR.face(2070, smile=-0.5, brow=1.0, jaw=0.6)
G1.stand(f0r, (503.6, 6.6), 10); G1.arms_idle(f0r); G1.face(2070, smile=-0.3, brow=1.0, jaw=0.4)
G1.walk([(503.6, 6.6), (504.4, 7.4)], 2075, 2110, stride=0.5, backward=True, arms=False)
DBL.stand(f0r, (497.4, 3.3), 250); DBL.arms_idle(f0r)
DBL.walk([(497.4, 3.3), (499.9, 3.9)], 2010, 2068, stride=0.9, lean=14)
DBL.spine(2068, flex=18, twist=-10, head=(-6, 0))
DBL.hand(2068, "R", (-0.12, -0.62, 1.32), (0, -1, 0.1), (1, 0, 0), pose="flat_palm", pole_char=(-0.5, 0.2, 1.2))
DBL.face(2040, smile=0.0, brow=-1.0); DBL.blink(f0r, f1, seed=15)
RFREEZE = 2074
ck(f0r, (499.3, -0.9, 1.6), (499.9, 4.0, 1.35), 26)
ck(RFREEZE, (499.6, 0.0, 1.6), (500.4, 4.0, 1.4), 28)
ck(f1, (499.8, 0.4, 1.6), (500.7, 4.0, 1.45), 32)
for n_ in range(6):
    overlay("rally%d" % n_, ui("ov_rally_%d.png" % n_), f0r if n_ == 0 else RFREEZE + 10 + (n_ - 1) * 12, RFREEZE + 10 + n_ * 12 - 1 if n_ < 5 else f1, 30)
portal(L[11])

# ================================================================== S10  SOMETHING WORSE: WANTED  2162-2509
f0, f1 = L[11], L[12 + 1] - 1
night_key(f0 - 1, 0.0); night_key(f0, 1.0)
LEAD.sit(f0, (300.0, 1.95), 0, SOFA_H, feet_fwd=0.56, flex=24)
typing(LEAD, f0, 2230, seed=5)
for k, p_ in enumerate(THUMBS): vis_obj([p_], L[8] + 40 + k * 8, 2239)
wanted0 = plane("Lap_wanted0", 0.29, 0.19, (0, 0, 0.0015), m=mat_img("SCR_wanted0", ui("wanted_0.png"), 1.5)); wanted0.parent = LAP_SCR
wanted1 = plane("Lap_wanted1", 0.29, 0.19, (0, 0, 0.0018), m=mat_img("SCR_wanted1", ui("wanted_1.png"), 1.5)); wanted1.parent = LAP_SCR
vis_obj([LAP_SCR], 1, f1); vis_obj([wanted0], 2240, f1); vis_obj([wanted1], 2461, f1)
# hand freezes, clicks, he leans back; hand to his mouth area (stays 5 cm off the face), eyes wide
LEAD.spine(2200, flex=26, head=(30, 0)); LEAD.face(2200, smile=-0.3, brow=-0.8)
LEAD.spine(2300, flex=18, head=(20, 0)); LEAD.face(2300, smile=-0.5, brow=0.9, jaw=0.3)
LEAD.sit(2330, (300.0, 1.95), 0, SOFA_H, feet_fwd=0.56, flex=6)
LEAD.spine(2360, flex=-4, head=(8, 0)); LEAD.face(2400, smile=-0.8, brow=1.0, jaw=0.5); LEAD.face(2461, smile=-1.0, brow=1.0, jaw=0.7)
LEAD.knee_hands(2330, SOFA_H, feet_fwd=0.56)
LEAD.hand(2400, "R", (-0.08, -0.26, 1.18), (0.2, -0.3, 1), (0.2, -1, 0), pose="relaxed", pole_char=(-0.5, 0.0, 0.9))
LEAD.hand(2460, "R", (-0.08, -0.27, 1.17), (0.2, -0.3, 1), (0.2, -1, 0), pose="relaxed", pole_char=(-0.5, 0.0, 0.9))
# slams the laptop shut and stands
lap_lid = [c for c in lap.children if "screen" in c.name]
LEAD.sit(2470, (300.0, 1.95), 0, SOFA_H, feet_fwd=0.56, flex=26)
LEAD.stand(2500, (300.0, 1.52), 0, crouch=0.0, flex=6); LEAD.arms_idle(2500)   # stands between the sofa front (1.55) and the coffee table (1.30)
LEAD.face(2490, smile=-0.6, brow=-1.0, jaw=0.2)
LEAD.blink(f0, f1, seed=16)
# camera: back out of the screen over his shoulder, 140 deg arc to his face
bpy.context.view_layer.update()
LSM = LAP_SCR.matrix_world; ln = (LSM.to_3x3() @ Vector((0, 0, 1))).normalized()
ck(f0, (301.05, 1.05, 1.15), (300.05, 1.25, 0.68), 40)
ck(2230, (300.95, 2.35, 1.5), (300.05, 1.15, 0.6), 30)
ck(2300, (301.3, 2.0, 1.25), (300.0, 1.3, 0.8), 30)
ck(2380, (300.9, 0.2, 1.05), (300.0, 1.85, 1.1), 32)
ck(2460, (300.6, 0.3, 1.15), (300.0, 1.9, 1.12), 36)
ck(2500, (301.2, -0.6, 1.3), (300.0, 1.4, 1.3), 28)
ck(f1, (301.0, -0.35, 1.45), (300.0, 1.5, 1.5), 30)     # v3: stays on LEAD (it turned to an empty wall)
portal(L[13])
