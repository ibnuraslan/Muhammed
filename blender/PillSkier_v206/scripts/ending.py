# exec'd by film.py after film_world.py (shared namespace). v205 director audit + client rule (Dec 28):
# the film ends on MAIN being helped/carried to the plane: SECOND (the rescuer) takes his weight, MAIN's left arm over his shoulders,
# SECOND's right arm round MAIN's back, MAIN limping on his injured right leg; both walk toward the parked plane (final shot f2718-FEND).
F_END0 = 2718                                         # v205 story order: the walk starts on "and carried him"
WALK_DIR = Vector((0.0, -1.0, 0.0))                   # toward the parked plane at (-1.1, -415.1)
M0 = LY + Vector((-0.55, -0.75, -LY.z))               # couple midpoint on the snow at the cut (beside where he lay)
SPEED = 0.42 / 60.0                                   # m per frame (slow, supported limp)
GAP = 0.31                                            # half the shoulder-to-shoulder spacing
LEFT_OF_MAIN = Vector((1.0, 0.0, 0.0))                # facing -Y, his left is +X

def mid(f):
    return M0 + WALK_DIR * SPEED * max(0, f - F_END0)

# ---- plane: parked from the cut at f2718 (it touches down during the ellipsis); its approach before the cut is unchanged
pfc = list(iter_fcurves(proot.animation_data.action))
v2678 = {(fc.data_path, fc.array_index): fc.evaluate(2717) for fc in pfc}
for fc in pfc:
    for kp in [k for k in fc.keyframe_points if k.co.x > 2717][::-1]: fc.keyframe_points.remove(kp)
    kp = fc.keyframe_points.insert(2717, v2678[(fc.data_path, fc.array_index)]); kp.interpolation = 'CONSTANT'
proot.location = (-1.1, -415.1, 0.55); proot.rotation_euler = (0, 0, math.radians(162))
for f in (F_END0, FEND):
    proot.keyframe_insert('location', frame=f); proot.keyframe_insert('rotation_euler', frame=f)

# ---- walk cycle on leg-IK foot targets (root-local, root faces +X): planted foot slides back at walking speed
def walk(FT, rest, f0, f1, period, stride, lift, phase, limp_side=None, step=4):
    for side, sgn in (('L', 0.0), ('R', 0.5)):
        tgt = FT[side][0]; r = rest[side]
        for f in range(f0, f1 + 1, step):
            ph = ((f - f0) / period + phase + sgn) % 1.0
            st = 0.62 if side != limp_side else 0.70                          # the injured right leg: shorter, lower swing (limp)
            if ph < st:   # stance: foot moves back linearly
                x = stride * (0.5 - ph / st); z = 0.0
            else:         # swing: forward + lift
                u = (ph - st) / (1 - st); x = stride * (-0.5 + u); z = (lift * (0.55 if side == limp_side else 1.0)) * math.sin(math.pi * u)
            tgt.location = (r.x + x, r.y, r.z + z); tgt.keyframe_insert('location', frame=f)

def rest_feet(rg):
    return {s: Vector(rg.data.bones['mixamorig:' + S_ + 'Foot'].head_local) for s, S_ in (('L', 'Left'), ('R', 'Right'))}

PERIOD, STRIDE = 72, 0.42 * 72 / 60.0
# MAIN: up from the snow (cut), facing the plane
for f in list(range(F_END0, FEND, 6)) + [FEND]:
    key_root(S, f, mid(f) - LEFT_OF_MAIN * GAP, yaw=-90.0)
key_root(S, F_END0 - 1, LY, pitch=-90)
for fc in iter_fcurves(root.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co.x == F_END0 - 1: kp.interpolation = 'CONSTANT'
        elif kp.co.x >= F_END0: kp.interpolation = 'LINEAR'
walk(S['FT'], rest_feet(rig), F_END0, FEND, PERIOD, STRIDE, 0.07, 0.0, limp_side='R')
for f in range(F_END0, FEND + 1, 12):
    bob = -0.035 + 0.015 * math.cos(4 * math.pi * (f - F_END0) / PERIOD)
    rig.location = (0, 0, bob); rig.keyframe_insert('location', frame=f)
    key_spine(rig, f, 12 + 3 * math.sin(2 * math.pi * (f - F_END0) / PERIOD), head_pitch=-4, head_yaw=0)
FTL.keyframe_insert('location', frame=F_END0 - 1); FTR.keyframe_insert('location', frame=F_END0 - 1)
rig.keyframe_insert('location', frame=F_END0 - 1)
# his arms: left over SECOND's shoulders (IK, sampled below), right hangs
tgtL, poL, ikL, crL = S['T']['L']
ikL.influence = 0.0; ikL.keyframe_insert('influence', frame=F_END0 - 1)
ikL.influence = 1.0; ikL.keyframe_insert('influence', frame=F_END0)
key_pose(rig, F_END0, {'RightArm': (0, 0, 12), 'LeftArm': (0, 0, -8)})
grip(rig, F_END0, 'L', 'cup'); grip(rig, F_END0, 'R', 'relaxed')

# SECOND: beside him on his left, same direction, his right arm round MAIN's back
r2s = S2['root']; rg2 = S2['rig']
for f in list(range(F_END0, FEND, 6)) + [FEND]:
    r2s.location = mid(f) + LEFT_OF_MAIN * GAP; r2s.rotation_euler = (0, 0, math.radians(-90))
    r2s.keyframe_insert('location', frame=f); r2s.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(r2s.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co.x >= F_END0: kp.interpolation = 'LINEAR'
walk(S2['FT'], rest_feet(rg2), F_END0, FEND, PERIOD, STRIDE, 0.09, 0.5)
for s_ in ('L', 'R'):
    kp_ = S2['FT'][s_][1]; kp_.location = (1.0, 0.15 if s_ == 'L' else -0.15, 0.5); kp_.keyframe_insert('location', frame=F_END0)
for f in range(F_END0, FEND + 1, 12):
    bob = 0.012 * math.cos(4 * math.pi * (f - F_END0) / PERIOD + math.pi)
    rg2.location = (0, 0, bob); rg2.keyframe_insert('location', frame=f)
    _ks(rg2, f, 8)
tgtRr, poRr = S2['T']['R'][0], S2['T']['R'][1]
tgtRl, poRl = S2['T']['L'][0], S2['T']['L'][1]
tgtRl.location = (0.05, 0.24, 0.88); tgtRl.keyframe_insert('location', frame=F_END0)      # his free hand low at his side
poRl.location = (-0.4, 0.8, 1.0); poRl.keyframe_insert('location', frame=F_END0)
grip(rg2, F_END0, 'L', 'relaxed'); grip(rg2, F_END0, 'R', 'cup')

# ---- arm targets sampled from each other's bodies (every 3 frames, root-local)
def bw(rg, bone, f):
    return rg.matrix_world @ rg.pose.bones['mixamorig:' + bone].head
for f_ in range(F_END0, FEND + 1, 3):
    sc.frame_set(f_); vl.update()
    shL = bw(rg2, 'Neck', f_); hip = bw(rig, 'Hips', f_)
    gM = shL + Vector((0.12, 0.13, 0.02))                                      # across his upper back, hand at the base of his neck / far trapezius
    tgtL.location = root.matrix_world.inverted() @ gM; tgtL.keyframe_insert('location', frame=f_)
    poL.location = root.matrix_world.inverted() @ (root.matrix_world @ Vector((-0.85, 0.55, 1.75))); poL.keyframe_insert('location', frame=f_)
    gS = hip + Vector((-0.14, 0.24, 0.10))                                     # on MAIN's right hip, across his back
    tgtRr.location = r2s.matrix_world.inverted() @ gS; tgtRr.keyframe_insert('location', frame=f_)
    poRr.location = (-0.5, -0.6, 1.1); poRr.keyframe_insert('location', frame=f_)
print('ENDING_DONE')
