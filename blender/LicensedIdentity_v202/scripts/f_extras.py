# ---- stage 2b: extras = posed snapshots of the support rig (shaven, other hair/clothes), baked + decimated, instanced with
# per-object looks. Soft/OOF backgrounds, crowds, technicians, workers, teller, the kid at the arcade.
C_EX = coll('EXTRAS')
XR = OB.new('ExtraSrc_ROOT', None); C_CH.objects.link(XR); off = SUPSRC.location.copy(); SUPSRC.parent = XR; SUPSRC.location = off
for o in SUPMP.values(): o.hide_render = False; o.hide_viewport = False
# the source support rig must be in the view layer, or the depsgraph never evaluates its pose and every snapshot is the rest pose
if C_SUPSRC.name not in [c.name for c in sc.collection.children_recursive]: C_CH.children.link(C_SUPSRC)
XA = mk_actor('xsrc', XR, SUPSRC, OB['Sup_Body'])
del ACT['xsrc']
POSES = {}
PF = {'idle': 9001, 'phone': 9002, 'sign': 9003, 'cheer': 9004, 'talk': 9005, 'seated': 9006, 'look_up': 9007}
for nm, f in PF.items():
    XA.stance(f, 0, 0, 0, 0); XA.legs(f, 'sit' if nm == 'seated' else 'stand')
    if nm in ('idle', 'look_up'): arms_down(XA, f)
    if nm == 'phone':
        XA.handL('R', f, (0.32, -0.04, 1.42), (0.1, 0.2, 1), (-1, 0, 0), 1.0, 'low'); XA.grip(f, 'R', 'flat')
        XA.handL('L', f, (0.06, 0.24, 0.84), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); XA.grip(f, 'L', 'relaxed')
    if nm == 'sign':
        XA.handL('R', f, (0.22, -0.06, 1.70), (0.1, 0.1, 1), (-0.3, 1, 0), 1.0, 'out'); XA.grip(f, 'R', 'fist')
        XA.handL('L', f, (0.22, 0.06, 1.52), (0.1, -0.1, 1), (-0.3, -1, 0), 1.0, 'out'); XA.grip(f, 'L', 'fist')
    if nm == 'cheer':
        XA.handL('R', f, (0.12, -0.20, 1.90), (0, 0, 1), (-1, 0, 0), 1.0, 'out'); XA.grip(f, 'R', 'fist')
        XA.handL('L', f, (0.06, 0.24, 0.84), (0.2, 0.05, -1), (0, -1, 0), 1.0, 'back'); XA.grip(f, 'L', 'relaxed')
    if nm == 'talk':
        XA.handL('R', f, (0.30, -0.18, 1.08), (0.8, -0.2, 0.3), (0, 0.3, 1), 1.0, 'out'); XA.grip(f, 'R', 'flat')
        XA.handL('L', f, (0.26, 0.20, 1.02), (0.8, 0.2, 0.2), (0, -0.3, 1), 1.0, 'out'); XA.grip(f, 'L', 'relaxed')
    if nm == 'seated':
        for s, sg in (('R', -1), ('L', 1)):
            XA.handL(s, f, (0.42, sg * 0.16, 0.76), (1, -sg * 0.1, -0.2), (0, 0, -1), 1.0, 'out'); XA.grip(f, s, 'relaxed')
    XA.body(f, 10 if nm == 'seated' else 2, -24 if nm == 'look_up' else (8 if nm == 'seated' else 0), 0, 0)
XA.finalize(breathe=False)
PELV = {}
for nm, f in PF.items():
    sc.frame_set(f); vl.update()
    PELV[nm] = (SUPSRC.matrix_world @ SUPSRC.pose.bones['mixamorig:Hips'].head) - V((XR.location.x, XR.location.y, 0))
    POSES[nm] = cast.bake_pose(SUPSRC, [o for o in SUPMP.values() if o.type == 'MESH'], 'Extra_' + nm, A.lib(), decimate=0.22)
for o in SUPMP.values(): o.hide_render = True; o.hide_viewport = True
print('EXTRA_POSES', {k: tuple(round(x, 2) for x in v.dimensions) for k, v in POSES.items()}, 'PELV', {k: round(v.z, 2) for k, v in PELV.items()})
assert len({tuple(round(x, 2) for x in v.dimensions) for v in POSES.values()}) > 3, 'extras snapshots are all the same (rig not evaluated)'
rx = random.Random(9)
def extra(pose, loc, yaw, look_i, scale=1.0, sway=True):
    o = A.place(POSES[pose], C_EX, loc, (0, 0, yaw), scale, name=f'X_{pose}')
    cast.set_look([o], shirt=cast.EXTRA_SHIRTS[look_i % len(cast.EXTRA_SHIRTS)], pants=cast.EXTRA_PANTS[look_i % len(cast.EXTRA_PANTS)],
                  hairval=rx.choice((0.3, 0.6, 1.0, 1.8, 2.6)), hairhue=rx.choice((0.5, 0.5, 0.54)), shaven=1.0, skin=rx.choice(('#FFFFFF', '#E8C9B4', '#C49A7E', '#8E6450', '#F3D9C9')))
    if sway:
        ph = rx.uniform(0, 6.28)
        for f in range(1, FEND + 1, 90):
            o.rotation_euler = (math.radians(0.8 * math.sin(f * 0.02 + ph)), math.radians(0.8 * math.cos(f * 0.017 + ph)), math.radians(yaw + 3 * math.sin(f * 0.011 + ph)))
            o.keyframe_insert('rotation_euler', frame=f)
    return o
# rally crowd: 44 people facing the stage (+Y), many with placards up; the copy's path stays clear
k = 0
for mk in RALLY['marks']:
    if (mk - LOC(RO, 1.6, 2.6)).length < 1.0 or (mk - LOC(RO, 2.2, 2.0)).length < 0.9: continue
    if 0.1 < mk.x - RO.x < 3.0 and 3.1 < mk.y - RO.y < 7.2: continue   # keep the phone-video corridor to the double clear (a crowd face took the push)
    pose = rx.choice(('idle', 'sign', 'cheer', 'phone', 'sign', 'idle'))
    o = extra(pose, mk, 90 + rx.uniform(-25, 25), k)
    if pose == 'sign':
        pl_ = RALLY['signs'][1 + (k % (len(RALLY['signs']) - 1))]
        pl_.location = o.matrix_world @ V((0.22, 0.0, 2.05)); pl_.rotation_euler = (0, 0, o.rotation_euler.z + math.radians(90))
    k += 1
for s_ in RALLY['signs'][1:]:
    if s_.location.z < 1.0: bpy.data.objects.remove(s_, do_unlink=True)   # unused placard: deleted (a hidden one is re-shown by the preview renderer)
# street: people on both sidewalks (soft), a group outside the cafe, passers-by who turn on "thief"
for i, (x, y, yaw, pose) in enumerate(((-6, 6.4, -90, 'talk'), (-5.3, 6.6, 90, 'idle'), (6.5, 6.6, 200, 'phone'), (13.5, 6.7, -80, 'idle'), (15.0, 4.9, 180, 'talk'),
                                       (23.0, 6.9, 250, 'idle'), (26.5, 6.8, 230, 'phone'), (33.0, 6.7, 160, 'look_up'), (34.0, 6.5, 200, 'phone'), (31.5, 4.6, 120, 'idle'),
                                       (-2.0, -5.6, 90, 'idle'), (9.0, -5.8, -90, 'talk'), (18.0, -5.5, 0, 'phone'), (27.0, -6.0, 180, 'idle'))):
    extra(pose, LOC(SO, x, y, 0.12), yaw, i + 3)
# office workers at the desks (seated, typing) + two standing by the meeting room
for i, (x, y) in enumerate(((-4.6, 1.55), (-2.6, 1.55), (0.6, 1.55), (2.6, 1.55), (4.6, 1.55), (0.6, 4.4), (2.6, 4.4))):
    extra('seated', LOC(OO, x + rx.uniform(-0.2, 0.2), y + 0.0, 0.0), 90 + rx.uniform(-10, 10), i + 7)
extra('talk', LOC(OO, -1.4, 3.6, 0), -150, 2); extra('idle', LOC(OO, -0.9, 3.9, 0), 20, 5)
# SEATING RULE: every seated extra sits on a chair (nearest desk chair turned to face him, seat centre under the pelvis)
import seatfit
chairs = [o for o in C_OFF.objects if o.name.startswith('Chair') and o.type == 'MESH']
used = set()
for x_ in [o for o in C_EX.objects if o.name.startswith('X_seated')]:
    sc.frame_set(1); vl.update()
    pv = x_.matrix_world @ PELV['seated']
    cands = [c for c in chairs if c not in used]
    if not cands: break
    ch = min(cands, key=lambda c: (c.matrix_world.translation.xy - pv.xy).length); used.add(ch)
    seat, cen, bdir = seatfit.measure(ch)
    fwd = V((math.cos(x_.rotation_euler.z), math.sin(x_.rotation_euler.z), 0))
    if bdir.length > 0:
        a_ = math.atan2(-fwd.y, -fwd.x) - math.atan2(bdir.y, bdir.x)
        ch.matrix_world = Matrix.Translation(cen) @ Matrix.Rotation(a_, 4, 'Z') @ Matrix.Translation(-cen) @ ch.matrix_world; vl.update()
        seat, cen, bdir = seatfit.measure(ch)
    ch.location += V((pv.x - cen.x, pv.y - cen.y, 0)) - fwd * 0.03; vl.update()
    seat, cen, bdir = seatfit.measure(ch)
    dg_ = bpy.context.evaluated_depsgraph_get(); lows = []
    for m_ in [x_] + [c for c in x_.children_recursive if c.type == 'MESH']:
        if m_.type != 'MESH': continue
        e_ = m_.evaluated_get(dg_); me_ = e_.to_mesh(); mw_ = e_.matrix_world
        lows += [p_.z for p_ in (mw_ @ v.co for v in me_.vertices) if (p_.xy - cen.xy).length < 0.22 and p_.z > seat - 0.25]
        e_.to_mesh_clear()
    dz = (seat + 0.006 - min(lows)) if lows else seat + 0.15 - pv.z
    for fc_owner in (x_,):
        if x_.animation_data: x_.animation_data_clear()
    x_.location.z += dz
    vl.update(); print('SEATFIT extra', x_.name, 'chair', ch.name, 'dz %+.3f' % dz, seatfit.clear_static([x_], ch, fwd, 400))
# booth technicians behind the monitor cart; bank teller + queue; the kid at the arcade cabinet
extra('talk', LOC(BO, -1.25, 3.45, 0), -70, 1); extra('idle', LOC(BO, -0.15, 3.7, 0), -100, 4)
extra('idle', LOC(KO, 0.9, 3.65, 0), -90, 6); extra('phone', LOC(KO, -2.6, 0.2, 0), 90, 8); extra('idle', LOC(KO, -1.4, 0.0, 0), 80, 9)
extra('idle', LOC(SO, 10.0, 9.35, 0.12), 90, 10, scale=0.72)
print('EXTRAS_DONE', len(C_EX.objects))
