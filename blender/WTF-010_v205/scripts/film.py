"""WTF-010 v201 stage 2: the film. blender -b set.blend --python film.py -- RIG.blend OUT.blend
Timed to the client VO (34.59 s): beat frames = 1 + round(s * 60) of the VO words (see TIMING.md / the director plan)."""
import bpy, math, sys, os
from mathutils import Vector as V, Euler, Matrix, Quaternion
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from lib import *
import base, char
A = sys.argv[sys.argv.index('--') + 1:]
RIG, OUT = A[0], A[1]
sc = bpy.context.scene; OB = bpy.data.objects
FEND = 2085
TOP = 0.788
base.world(); base.lights()
root, rig, body = base.append_main(RIG)
base.gloves(body)
# v203: eyes read at medium distance (director: blank white with tiny pupils). Bigger, warmer iris; softer sclera.
_cr = bpy.data.materials['Main_Eye'].node_tree.nodes['Color Ramp'].color_ramp
_EYE = [(0.0, (0.003, 0.003, 0.003)), (0.24, (0.005, 0.004, 0.004)), (0.28, (0.09, 0.045, 0.02)), (0.47, (0.19, 0.10, 0.04)),
        (0.66, (0.07, 0.035, 0.015)), (0.72, (0.03, 0.025, 0.02)), (0.77, (0.50, 0.47, 0.44)), (0.90, (0.47, 0.43, 0.40)), (1.0, (0.42, 0.33, 0.30))]
while len(_cr.elements) > 1: _cr.elements.remove(_cr.elements[-1])
_cr.elements[0].position = 0.0; _cr.elements[0].color = (*_EYE[0][1], 1.0)
for _p, _c in _EYE[1:]:
    _e = _cr.elements.new(_p); _e.color = (*_c, 1.0)
for _e in _cr.elements:
    if 0.25 < _e.position < 0.73: _e.color = (_e.color[0] * 0.75, _e.color[1] * 0.75, _e.color[2] * 0.75, 1.0)
bpy.data.materials['Main_Eye'].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.15   # less wall reflection over the iris
P = 'mixamorig:'
def ob(n): return OB[n]
LIME = '#B6FF3B'

# ======================================================================= MAIN
# positions (constant jumps happen only while he is off camera): A f1-399 centre, B f400-1641 at the dish, C f1642- at the box
char.root_keys(root, [(1, 0.05, 0.64, -90), (400, -0.30, 0.64, -90), (1642, 0.60, 0.64, -90)])
T = {}
for s, S in (('R', 'Right'), ('L', 'Left')):
    T[s] = (ob('IK_' + s), ob('Pole_' + s), rig.pose.bones[P + S + 'ForeArm'].constraints['IK'], rig.pose.bones[P + S + 'Hand'].constraints['HandRot'])
    T[s][0].rotation_mode = 'QUATERNION'
bpy.context.view_layer.update()
RREST = {s: (rig.matrix_world @ rig.pose.bones[P + S + 'Hand'].matrix).to_3x3() for s, S in (('R', 'Right'), ('L', 'Left'))}

def hand(side, f, loc, R, pole, infl=1.0):
    tg, po, ik, cr = T[side]
    tg.location = loc; tg.rotation_quaternion = R.to_quaternion(); po.location = pole
    tg.keyframe_insert('location', frame=f); tg.keyframe_insert('rotation_quaternion', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f); cr.influence = infl; cr.keyframe_insert('influence', frame=f)

def ik_off(f):
    for s in 'RL':
        tg, po, ik, cr = T[s]
        ik.influence = 0; cr.influence = 0; ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)

def rx(d): return Matrix.Rotation(math.radians(d), 3, 'X')
def rz(d): return Matrix.Rotation(math.radians(d), 3, 'Z')
def ry(d): return Matrix.Rotation(math.radians(d), 3, 'Y')

REL = {'RightForeArm': (0, 0, 16), 'LeftForeArm': (0, 0, 16), 'RightArm': (0, 0, 0), 'LeftArm': (0, 0, 0)}
def pose(f, spine=0, spine1=0, head_yaw=0, head_pitch=0, neck_pitch=0, arms=True, hips_y=0):
    d = {'Spine': (spine, 0, 0), 'Spine1': (spine1, 0, 0), 'Spine2': (spine1 * 0.5, 0, 0), 'Neck': (neck_pitch, head_yaw * 0.35, 0),
         'Head': (head_pitch, head_yaw * 0.65, 0)}
    if arms: d.update(REL)
    char.key_pose(rig, f, d)

def fingers(f, preset):
    for s in 'RL': char.grip(rig, f, s, preset)

BR = {s: rx(-95) @ RREST[s] for s in 'RL'}
def bench_hands(f, x, infl=1.0):
    for s, sx in (('R', -1), ('L', 1)):
        hand(s, f, (x + sx * 0.24, 0.43, TOP + 0.035), BR[s], (x + sx * 0.6, 0.9, 0.9), infl)
# ---- B1 hook (1-118): hands already rising at f1, palms meet f41 (clean flat contact), part by f60, lower, lean toward the tank
X0, Y0 = 0.05, 0.40
CL = {'R': rx(-128) @ RREST['R'], 'L': rx(-128) @ RREST['L']}
for s, sx in (('R', -1), ('L', 1)):
    pole = (X0 + sx * 0.5, 0.95, 0.85)
    hand(s, 1, (X0 + sx * 0.24, Y0 + 0.04, 1.14), CL[s], pole)          # v204: hands wide apart at f1
    hand(s, 28, (X0 + sx * 0.22, Y0, 1.22), CL[s], pole)
    hand(s, 37, (X0 + sx * 0.12, Y0 - 0.01, 1.23), CL[s], pole)
    hand(s, 41, (X0 + sx * 0.046, Y0 - 0.01, 1.23), CL[s], pole)      # clap 1 (5 mm palm gap, measured)
    hand(s, 44, (X0 + sx * 0.05, Y0 - 0.01, 1.23), CL[s], pole)
    hand(s, 52, (X0 + sx * 0.17, Y0, 1.23), CL[s], pole)
    hand(s, 59, (X0 + sx * 0.046, Y0 - 0.01, 1.23), CL[s], pole)      # clap 2
    hand(s, 62, (X0 + sx * 0.05, Y0 - 0.01, 1.23), CL[s], pole)
    hand(s, 74, (X0 + sx * 0.18, Y0 + 0.01, 1.19), CL[s], pole)
    hand(s, 96, (X0 + sx * 0.20, Y0 + 0.10, 1.00), rx(-60) @ RREST[s], pole, 0.6)
    hand(s, 118, (X0 + sx * 0.22, Y0 + 0.2, 0.95), RREST[s], pole, 0.0)
fingers(1, 'flat'); fingers(60, 'flat'); fingers(80, 'relaxed')
pose(1, 2, 2, 0, -4); pose(41, 6, 3, 0, 4); pose(50, 3, 2, 0, -3); pose(59, 6, 3, 2, 4); pose(70, 6, 3, 8, 6); pose(95, 10, 4, 18, 14)   # looks down toward the tank
pose(150, 4, 2, 10, 8); pose(250, 4, 2, 8, 8)
# ---- B3 head shake at the motor (330-360): small left-right
pose(300, 6, 3, -6, 14); pose(322, 6, 3, -6, 16); pose(332, 6, 3, -16, 16); pose(342, 6, 3, 6, 16); pose(352, 6, 3, -12, 15); pose(364, 6, 3, -2, 12)
pose(399, 6, 3, -2, 12)
# ---- at the dish (B): leaning to the microscope eyepiece then straightening up at 'laboratory' (f675)
pose(400, 22, 10, 25, 10); pose(640, 22, 10, 25, 10); pose(680, 8, 4, 10, 4); pose(715, 2, 2, -8, 6); pose(760, 3, 2, -4, 18)
pose(900, 4, 3, 4, 22); pose(985, 6, 3, 0, 20)
# B7: leans on the bench with both palms, watching the strips pump; head and face beats about every 40 f
bench_hands(985, -0.30, 0.0); bench_hands(1003, -0.30); bench_hands(1238, -0.30); bench_hands(1256, -0.30, 0.0)
fingers(985, 'relaxed'); fingers(1003, 'flat'); fingers(1238, 'flat'); fingers(1256, 'relaxed')
pose(1003, 16, 7, 0, 14); pose(1035, 21, 9, 24, 6); pose(1068, 13, 5, -20, 18); pose(1100, 21, 9, 16, 4); pose(1132, 12, 5, -22, 16); pose(1160, 19, 8, 12, 8)
pose(1195, 13, 6, -14, 14); pose(1225, 18, 8, 10, 8); pose(1240, 12, 5, 2, 14); pose(1256, 4, 3, 2, 18)
# hands on the bench edge while leaning (contact on the top, palms down), then off
bench_hands(399, -0.30, 0.0); bench_hands(400, -0.30); bench_hands(660, -0.30); bench_hands(700, -0.30, 0.0)
fingers(400, 'flat'); fingers(700, 'relaxed')
# ---- B8 (1253-1387): hands-off gesture: steps back (root shift 0.12 m over 20 f, feet hidden by the bench), open palms at chest, lower
rl = root.animation_data.action
OPEN = {s: rx(-100) @ rz(0) @ RREST[s] for s in 'RL'}
for s, sx in (('R', -1), ('L', 1)):
    pole = (-0.30 + sx * 0.6, 1.0, 0.9)
    hand(s, 1268, (-0.30 + sx * 0.22, 0.62, 0.95), RREST[s], pole, 0.0)
    hand(s, 1290, (-0.30 + sx * 0.25, 0.42, 1.18), OPEN[s], pole, 1.0)
    hand(s, 1308, (-0.30 + sx * 0.31, 0.44, 1.22), OPEN[s], pole, 1.0)   # v204: palms keep moving (spread, lift)
    hand(s, 1330, (-0.30 + sx * 0.26, 0.43, 1.15), OPEN[s], pole, 1.0)
    hand(s, 1365, (-0.30 + sx * 0.22, 0.60, 0.98), RREST[s], pole, 0.0)
fingers(1268, 'relaxed'); fingers(1290, 'flat'); fingers(1340, 'flat'); fingers(1365, 'relaxed')
pose(1268, 2, 1, 0, 6); pose(1295, -2, 0, 0, 0); pose(1330, -2, 0, 6, 2); pose(1370, 3, 2, 0, 16)
# ---- B9 tweezers (1388-1642): LEFT hand (camera right) holds the tweezers in a fist grip; the strip is placed on the build robot
TW = ob('Tweezers'); BDC = V((-0.12, 0.20, TOP)); Xb = -0.30
BSTW = ob('Build_Strip'); bpy.context.view_layer.update()
STRIP_W = BSTW.matrix_world.copy()          # where the strip must land (on the build robot)
TW.rotation_mode = 'QUATERNION'
def tw_key(f, tip, yaw_deg, pitch_deg):
    """tweezers: local +X runs from the back end (0) to the tips (0.12). Place tips at `tip`, blades pitched down."""
    R = (Matrix.Rotation(math.radians(yaw_deg), 3, 'Z') @ Matrix.Rotation(math.radians(pitch_deg), 3, 'Y'))
    x = R @ V((1, 0, 0)); TW.location = V(tip) - x * 0.12; TW.rotation_quaternion = R.to_quaternion()
    TW.keyframe_insert('location', frame=f); TW.keyframe_insert('rotation_quaternion', frame=f)
TIP_LAND = STRIP_W.translation + V((0, 0, 0.0065))
YAW = -125                                   # tweezers come from his left hand side, pointing toward the build dish
tw_key(1388, TIP_LAND + V((0.10, 0.10, 0.20)), YAW, 35)
tw_key(1420, TIP_LAND + V((0.02, 0.03, 0.07)), YAW, 50)
tw_key(1470, TIP_LAND, YAW, 55)
tw_key(1478, TIP_LAND, YAW, 55)
tw_key(1505, TIP_LAND + V((0.03, 0.05, 0.10)), YAW, 45)
tw_key(1580, V((Xb + 0.30, 0.34, TOP + 0.10)), -150, 20)
tw_key(1600, V((Xb + 0.30, 0.30, TOP + 0.0055)), -150, 0)
tw_key(FEND, V((Xb + 0.30, 0.30, TOP + 0.0055)), -150, 0)
key_hide(TW, 1, True); key_hide(TW, 1388, False)
for c_ in TW.children: key_hide(c_, 1, True); key_hide(c_, 1388, False)
# strip in the tips: parented to the tweezers with an offset that makes it coincide with the landed strip at f1470
LS = ob('LooseStrip'); sc.frame_set(1470); bpy.context.view_layer.update()
LS.parent = TW; LS.matrix_parent_inverse = Matrix.Identity(4); LS.matrix_basis = TW.matrix_world.inverted() @ STRIP_W
LS.data = BSTW.data          # identical mesh + shape keys as the landed strip: no pop at the hand-over (f1470)
# hand follows the tweezers: a handle empty in the fist, IK_L copies it 1388-1600
HD = bpy.data.objects.new('TwHandle', None); sc.collection.objects.link(HD); HD.parent = TW
sc.frame_set(1420); bpy.context.view_layer.update()
Mt = TW.matrix_world.copy(); xt = Mt.to_3x3() @ V((1, 0, 0))
# grip: wrist 6 cm behind the back end, 3 cm above; hand rotation = rest rotation turned so the fingers wrap the shaft
GR = rx(-150) @ rz(-25) @ RREST['L']
Mh = GR.to_4x4(); Mh.translation = Mt.translation + xt * 0.035 + V((0.0, 0.0, 0.0)) - (GR @ V((0, 1, 0))) * 0.085
HD.matrix_parent_inverse = Matrix.Identity(4); HD.matrix_basis = Mt.inverted() @ Mh
ctc = T['L'][0].constraints.new('COPY_TRANSFORMS'); ctc.target = HD
for f, v in ((1, 0), (1387, 0), (1388, 1), (1600, 1), (1601, 0)): ctc.influence = v; ctc.keyframe_insert('influence', frame=f)
pole = (Xb + 0.65, 0.95, 0.95)
hand('L', 1387, (Xb + 0.22, 0.62, 0.95), RREST['L'], pole, 0.0)
hand('L', 1388, (Xb + 0.22, 0.30, 0.98), GR, pole, 1.0)
hand('L', 1600, (Xb + 0.22, 0.30, 0.98), GR, pole, 1.0)
hand('L', 1630, (Xb + 0.25, 0.62, 0.95), RREST['L'], pole, 0.0)
hand('R', 1388, (Xb - 0.24, 0.43, TOP + 0.035), BR['R'], (Xb - 0.6, 0.9, 0.9), 1.0)     # right palm on the bench (steadies him)
hand('R', 1600, (Xb - 0.24, 0.43, TOP + 0.035), BR['R'], (Xb - 0.6, 0.9, 0.9), 1.0)
hand('R', 1640, (Xb - 0.22, 0.62, 0.95), RREST['R'], (Xb - 0.6, 0.9, 0.9), 0.0)
char.grip(rig, 1388, 'R', 'flat'); char.grip(rig, 1388, 'L', 'relaxed'); char.grip(rig, 1600, 'L', 'relaxed'); char.grip(rig, 1630, 'L', 'relaxed')
pose(1388, 18, 8, 10, 22); pose(1470, 22, 10, 12, 26); pose(1520, 14, 6, 10, 20); pose(1600, 5, 3, 0, 12); pose(1641, 5, 3, 0, 12)
# ---- C: B10 button (index press f1653) + B11 nod and loop (hands part for the clap)
BTN = ob('Button'); BTNW = BTN.matrix_world.translation.copy()
PR = BR['L']
pole = (0.60 + 0.6, 0.95, 0.9)
hand('L', 1642, (0.60 + 0.25, 0.40, 1.02), PR, pole, 1.0)
hand('L', 1648, (BTNW.x + 0.0, BTNW.y + 0.075, BTNW.z + 0.060), PR, pole, 1.0)
hand('L', 1653, (BTNW.x + 0.0, BTNW.y + 0.072, BTNW.z + 0.030), PR, pole, 1.0)
hand('L', 1662, (BTNW.x + 0.0, BTNW.y + 0.072, BTNW.z + 0.030), PR, pole, 1.0)
hand('L', 1700, (0.60 + 0.25, 0.42, 1.05), PR, pole, 1.0)
hand('L', 1740, (0.60 + 0.22, 0.60, 0.96), RREST['L'], pole, 0.0)
hand('R', 1642, (0.38, 0.62, 0.95), RREST['R'], (0.0, 0.9, 0.9), 0.0)
char.grip(rig, 1642, 'L', 'flat'); char.grip(rig, 1700, 'L', 'flat'); char.grip(rig, 1730, 'L', 'relaxed')
pose(1642, 14, 6, 8, 20); pose(1660, 16, 7, 8, 22); pose(1710, 6, 3, -10, 16); pose(1795, 6, 3, -14, 18)
# B11 ending: proud nods while the robot wins, hands rise for the loop clap
pose(1965, 9, 4, -20, 12); pose(1990, 6, 3, -10, 4); pose(2010, 2, 1, -2, -6); pose(2025, 3, 2, 4, 6); pose(2048, 5, 3, 0, 2); pose(2062, 3, 2, 0, -4); pose(2085, 2, 2, 6, -2)
for s, sx in (('R', -1), ('L', 1)):
    pole = (0.60 + sx * 0.5, 0.95, 0.85)
    hand(s, 2022, (0.60 + sx * 0.22, 0.60, 0.95), RREST[s], pole, 0.0)
    hand(s, 2040, (0.60 + sx * 0.22, 0.45, 1.18), CL[s], pole, 1.0)    # v204: he claps twice as the robot wins
    hand(s, 2050, (0.60 + sx * 0.046, 0.44, 1.22), CL[s], pole, 1.0)
    hand(s, 2053, (0.60 + sx * 0.05, 0.44, 1.22), CL[s], pole, 1.0)
    hand(s, 2060, (0.60 + sx * 0.16, 0.45, 1.22), CL[s], pole, 1.0)
    hand(s, 2066, (0.60 + sx * 0.046, 0.44, 1.22), CL[s], pole, 1.0)
    hand(s, 2069, (0.60 + sx * 0.05, 0.44, 1.22), CL[s], pole, 1.0)
    hand(s, 2085, (0.60 + sx * 0.20, 0.46, 1.17), CL[s], pole, 1.0)
fingers(2030, 'flat')
# face beats + blinks
char.face_beats(body, [(1, 'concentrate', 6), (36, 'halfsmile', 6), (52, 'knowing', 10), (110, 'hopeful', 12), (200, 'awe_smile', 14),
                       (300, 'squint', 10), (330, 'annoyed', 8) if False else (330, 'concentrate', 8), (370, 'halfsmile', 10),
                       (640, 'concentrate', 10), (690, 'aha', 10), (740, 'knowing', 12), (900, 'concentrate', 12), (1003, 'concentrate', 10), (1080, 'halfsmile', 10), (1160, 'aha', 8), (1205, 'knowing', 10), (1250, 'halfsmile', 10),
                       (1295, 'aha', 8), (1330, 'proud', 12), (1388, 'concentrate', 10), (1470, 'concentrate', 10), (1530, 'knowing', 12),
                       (1642, 'halfsmile', 8), (1660, 'aha', 8), (1720, 'awe_smile', 12), (1990, 'proud', 10), (2025, 'proud_peak', 10),
                       (2060, 'knowing', 10)], FEND)
char.blinks(body, [70, 180, 265, 350, 700, 790, 905, 1010, 1240, 1310, 1420, 1560, 1690, 1760, 1985, 2045])

# ======================================================================= ROBOTS, MUSCLE, DEVICES
def drv(idb, path, expr, idx=-1, vars_=()):
    fc = idb.driver_add(path, idx) if idx >= 0 else idb.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    for name, tid, tpath in vars_:
        v = d.variables.new(); v.name = name; v.type = 'SINGLE_PROP'; v.targets[0].id = tid; v.targets[0].data_path = tpath
    d.expression = expr; return fc

def swim_rig(rname, phase=0.0):
    """robot root custom props: amp (stroke amplitude, keyed), rate (Hz), ph (phase accumulator keyed linearly)."""
    r = ob(rname); r['amp'] = 0.0; r['ph'] = 0.0
    for sy, side in ((-1, 'L'), (1, 'R')):
        tl = ob(f'{rname}_Tail{side}'); sd = tl.modifiers['Bend']
        drv(sd, 'angle', f'amp*sin(ph*6.2832)*{sy}', vars_=(('amp', r, '["amp"]'), ('ph', r, '["ph"]')))
    st = ob(f'{rname}_Strip').data.shape_keys.key_blocks['Contract']
    drv(st, 'value', 'min(1,max(0,(amp/0.9)*(0.5+0.5*sin(ph*6.2832))))', vars_=(('amp', r, '["amp"]'), ('ph', r, '["ph"]')))
    return r
def key_prop(o, prop, f, v, interp='LINEAR'):
    o[prop] = v; o.keyframe_insert(f'["{prop}"]', frame=f)
R1 = swim_rig('Robot'); R2 = swim_rig('Twin'); R3 = swim_rig('Build')
TK = V((0.30, -0.05, TOP)); FL = TK.z + 0.15 - 0.009   # v204: at the water surface (half submerged), not on the floor
# phase: 2 Hz strokes => ph grows 2/60 per frame (linear keys)
for r, rate in ((R1, 2.2), (R2, 1.6), (R3, 1.4)):
    key_prop(r, 'ph', 1, 0.0); key_prop(r, 'ph', FEND, rate * FEND / 60.0)
set_interp(R1, 'LINEAR'); set_interp(R2, 'LINEAR'); set_interp(R3, 'LINEAR')
def amp(r, keys):
    for f, v in keys: key_prop(r, 'amp', f, v)
amp(R1, [(1, 0.0), (40, 0.0), (46, 0.5), (60, 0.15), (172, 0.15), (180, 0.9), (190, 0.25), (198, 0.9), (1795, 0.9), (1800, 1.2), (FEND, 1.2)])
amp(R2, [(1, 0.0), (1790, 0.0), (1800, 0.7), (FEND, 0.7)])
amp(R3, [(1, 0.0), (1530, 0.0), (1548, 0.9), (1640, 0.9)])
# robot 1 path in the tank: rests (twitch at the clap f41-46), swims L->R from f198, loops back for B4, turns at f1716/f1743, races in B11
def rkey(r, f, x, y, yaw):
    r.location = (TK.x + x, TK.y + y, FL); r.rotation_euler = (0, 0, math.radians(yaw))
    r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
rkey(R1, 1, -0.15, 0.02, 0); rkey(R1, 198, -0.15, 0.02, 0); rkey(R1, 300, -0.02, 0.0, 4); rkey(R1, 360, 0.03, -0.005, 6)
rkey(R1, 547, 0.10, -0.02, 10)
rkey(R1, 548, -0.12, 0.0, 0)                                  # off camera from 548 to 1642 (dish/build beats)
rkey(R1, 1643, -0.12, 0.0, 0); rkey(R1, 1700, -0.07, 0.0, 0); rkey(R1, 1716, -0.05, 0.0, 0); rkey(R1, 1730, -0.035, 0.015, 35)
rkey(R1, 1743, -0.02, 0.03, 20); rkey(R1, 1758, -0.005, 0.03, -30); rkey(R1, 1775, 0.01, 0.015, -15); rkey(R1, 1795, 0.02, 0.01, 0)
rkey(R1, 1796, -0.17, -0.035, 0); rkey(R1, 1832, -0.08, -0.035, 0); rkey(R1, 1900, 0.10, -0.035, 0); rkey(R1, 1960, 0.17, -0.035, 0)
rkey(R1, FEND, 0.17, -0.035, 0)
def rk2(f, x, y): R2.location = (TK.x + x, TK.y + y, FL); R2.keyframe_insert('location', frame=f)
R2.rotation_euler = (0, 0, 0)
rk2(1, -0.17, 0.05); rk2(1795, -0.17, 0.05); rk2(1796, -0.13, 0.03); rk2(1832, -0.08, 0.03); rk2(1900, -0.02, 0.03); rk2(FEND, 0.06, 0.03)
for o in (R1, R2):
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for k in fc.keyframe_points:
                if int(k.co.x) in (547, 1642, 1795): k.interpolation = 'CONSTANT'
# twin only in the tank for the race (B11); hidden before (no duplicate robot reading in B2-B4)
key_hide(R2, 1, True); key_hide(R2, 1796, False)
for c_ in R2.children_recursive:
    key_hide(c_, 1, True); key_hide(c_, 1796, False)
# ripple texture follows robot 1
RIP = ob('RippleDriver'); RIP.parent = R1
# ---- v204: real water. Fine surface grid + GN ripples (rings round each robot + a V wake behind it), tinted water body.
import bmesh as _bm
WS = ob('WaterSurface'); WZ = WS.location.z if abs(WS.location.z) > 0.1 else TK.z + 0.15
_wmat = WS.data.materials[0]
_me = bpy.data.meshes.new('WaterGrid'); _b = _bm.new()
_bm.ops.create_grid(_b, x_segments=300, y_segments=152, size=0.5)
for _v in _b.verts: _v.co.x *= 0.448 * 2 / 1.0 / 2; _v.co.y *= 0.228 * 2 / 1.0 / 2
_b.to_mesh(_me); _b.free()
for _p in _me.polygons: _p.use_smooth = True
WS2 = bpy.data.objects.new('WaterSurface2', _me); WS.users_collection[0].objects.link(WS2); _me.materials.append(_wmat)
WS2.location = (TK.x, TK.y, TK.z + 0.15)
WS.hide_render = True; WS.hide_viewport = True
_g = bpy.data.node_groups.new('Wake', 'GeometryNodeTree')
_g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
_g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
GN = _g.nodes; GL = _g.links
gi = GN.new('NodeGroupInput'); go = GN.new('NodeGroupOutput'); sp = GN.new('GeometryNodeSetPosition'); pos = GN.new('GeometryNodeInputPosition')
tm = GN.new('GeometryNodeInputSceneTime')
def M(op, a=None, b=None, va=0.0, vb=0.0):
    n = GN.new('ShaderNodeMath'); n.operation = op
    if a is not None: GL.new(a, n.inputs[0])
    else: n.inputs[0].default_value = va
    if b is not None: GL.new(b, n.inputs[1])
    else: n.inputs[1].default_value = vb
    return n.outputs[0]
def VM(op, a, b=None, vb=None):
    n = GN.new('ShaderNodeVectorMath'); n.operation = op; GL.new(a, n.inputs[0])
    if b is not None: GL.new(b, n.inputs[1])
    elif vb is not None: n.inputs[1].default_value = vb
    return n
total = None
for rob in (R1, R2):
    oi = GN.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = rob; oi.transform_space = 'RELATIVE'
    d = VM('SUBTRACT', pos.outputs['Position'], oi.outputs['Location']).outputs[0]
    dxy = VM('MULTIPLY', d, vb=(1, 1, 0)).outputs[0]
    dist = VM('LENGTH', dxy).outputs['Value']
    rv = GN.new('FunctionNodeRotateVector'); rv.inputs['Vector'].default_value = (1, 0, 0); GL.new(oi.outputs['Rotation'], rv.inputs['Rotation'])
    fwd = VM('MULTIPLY', rv.outputs[0], vb=(1, 1, 0)).outputs[0]
    along = VM('DOT_PRODUCT', dxy, fwd).outputs['Value']
    lat = VM('LENGTH', VM('SUBTRACT', dxy, VM('SCALE', fwd, None).outputs[0]).outputs[0]).outputs['Value']
    # (fix the SCALE input: fwd * along)
    _scl = [n for n in GN if n.type == 'VECT_MATH' and n.operation == 'SCALE'][-1]; GL.new(along, _scl.inputs['Scale'])
    rings = M('MULTIPLY', M('SINE', M('SUBTRACT', M('MULTIPLY', dist, None, vb=420.0), M('MULTIPLY', tm.outputs['Seconds'], None, vb=14.0))),
              M('EXPONENT', M('MULTIPLY', dist, None, vb=-1 / 0.016)))
    behind = M('MULTIPLY', along, None, vb=-1.0)
    width = M('ADD', M('MULTIPLY', behind, None, vb=0.36), None, vb=0.004)
    cone = M('MAXIMUM', M('SUBTRACT', None, M('DIVIDE', lat, width), va=1.0), None, vb=0.0)
    pos_b = M('GREATER_THAN', behind, None, vb=0.0)
    fade = M('EXPONENT', M('MULTIPLY', behind, None, vb=-1 / 0.07))
    wave = M('SINE', M('ADD', M('MULTIPLY', behind, None, vb=650.0), M('MULTIPLY', tm.outputs['Seconds'], None, vb=11.0)))
    # divergent arms along the V edges (Kelvin ~19.5 deg): a bright ridge where lat ~ 0.35 * behind
    arm_d = M('DIVIDE', M('SUBTRACT', lat, M('MULTIPLY', behind, None, vb=0.35)), None, vb=0.006)
    arm = M('EXPONENT', M('MULTIPLY', M('MULTIPLY', arm_d, arm_d), None, vb=-1.0))
    armw = M('SINE', M('ADD', M('MULTIPLY', behind, None, vb=420.0), M('MULTIPLY', tm.outputs['Seconds'], None, vb=9.0)))
    wake = M('MULTIPLY', M('MULTIPLY', M('ADD', M('MULTIPLY', M('MULTIPLY', wave, cone), None, vb=0.7), M('MULTIPLY', M('MULTIPLY', arm, armw), None, vb=1.6)), pos_b), fade)
    amp = GN.new('ShaderNodeValue'); amp.label = rob.name + '_amp'
    fc = amp.outputs[0].driver_add('default_value'); dv = fc.driver; dv.type = 'SCRIPTED'
    vv = dv.variables.new(); vv.name = 'a'; vv.targets[0].id = rob; vv.targets[0].data_path = '["amp"]'; dv.expression = 'min(a, 1.2)'
    h = M('MULTIPLY', M('ADD', M('MULTIPLY', rings, None, vb=0.25), wake), amp.outputs[0])
    total = h if total is None else M('ADD', total, h)
off = GN.new('ShaderNodeCombineXYZ'); GL.new(M('MULTIPLY', total, None, vb=0.0012), off.inputs['Z'])
GL.new(gi.outputs[0], sp.inputs['Geometry']); GL.new(off.outputs[0], sp.inputs['Offset']); GL.new(sp.outputs[0], go.inputs[0])
_mod = WS2.modifiers.new('Wake', 'NODES'); _mod.node_group = _g
# fine ambient ripples on top (noise) via the old displace texture
_d2 = WS2.modifiers.new('Ripple', 'DISPLACE'); _d2.texture = bpy.data.textures['Ripple']; _d2.strength = 0.00025
_d2.texture_coords = 'GLOBAL'
# glossier surface so the ripples catch the light; faint aqua tint
for _n in _wmat.node_tree.nodes:
    if _n.type == 'BSDF_GLOSSY': _n.inputs['Roughness'].default_value = 0.04
    if _n.type == 'MATH' and _n.operation == 'MULTIPLY': _n.inputs[1].default_value = 0.65
# ripple crests read from any angle: where the surface tilts, a soft white sheen (like light catching wavelets)
_WN = _wmat.node_tree.nodes; _WL = _wmat.node_tree.links
_out = [n for n in _WN if n.type == 'OUTPUT_MATERIAL'][0]; _src = _out.inputs['Surface'].links[0].from_socket
_geo = _WN.new('ShaderNodeNewGeometry'); _sep = _WN.new('ShaderNodeSeparateXYZ'); _WL.new(_geo.outputs['Normal'], _sep.inputs[0])
_t = _WN.new('ShaderNodeMath'); _t.operation = 'SUBTRACT'; _t.inputs[0].default_value = 1.0; _WL.new(_sep.outputs['Z'], _t.inputs[1])
_k = _WN.new('ShaderNodeMath'); _k.operation = 'MULTIPLY'; _k.use_clamp = True; _k.inputs[1].default_value = 40.0; _WL.new(_t.outputs[0], _k.inputs[0])
_k2 = _WN.new('ShaderNodeMath'); _k2.operation = 'MULTIPLY'; _k2.inputs[1].default_value = 0.4; _WL.new(_k.outputs[0], _k2.inputs[0])
_wh = _WN.new('ShaderNodeBsdfDiffuse'); _wh.inputs['Color'].default_value = (1, 1, 1, 1)
_mx = _WN.new('ShaderNodeMixShader'); _WL.new(_k2.outputs[0], _mx.inputs[0]); _WL.new(_src, _mx.inputs[1]); _WL.new(_wh.outputs[0], _mx.inputs[2])
_WL.new(_mx.outputs[0], _out.inputs['Surface'])
# water body: tinted transparent box from the gel to the surface (the robot's submerged half reads tinted)
_wb = bpy.data.objects.get('WaterBody')
bpy.ops.mesh.primitive_cube_add(size=1, location=(TK.x, TK.y, TK.z + 0.026 + (0.15 - 0.026) / 2 - 0.0006))
_wb = bpy.context.object; _wb.name = 'WaterBody'; _wb.scale = (0.446, 0.226, 0.15 - 0.026 - 0.0012)
bpy.ops.object.transform_apply(scale=True)
import bmesh as _bm2
_bb = _bm2.new(); _bb.from_mesh(_wb.data)
_bm2.ops.delete(_bb, geom=[f for f in _bb.faces if f.normal.z < 0.9], context='FACES')   # v205: top face only (no tinted box seen from the side)
_bb.to_mesh(_wb.data); _bb.free()
_wbm = bpy.data.materials.new('WaterBody'); _wbm.use_nodes = True; _N = _wbm.node_tree.nodes
for _n in list(_N):
    if _n.type == 'BSDF_PRINCIPLED': _N.remove(_n)
_tr = _N.new('ShaderNodeBsdfTransparent'); _tr.inputs['Color'].default_value = (*srgb('#CFF4F6'), 1)
_wbm.node_tree.links.new(_tr.outputs[0], _N['Material Output'].inputs['Surface']); _wb.data.materials.append(_wbm)
# ---- dish strips: grow (B5), connected (B6), alternate contract/stretch (B6 slow, B7 fast), thicken (B7 end, f1205)
SA, SB = ob('StripA'), ob('StripB')
kA, kB = SA.data.shape_keys.key_blocks, SB.data.shape_keys.key_blocks
def sk(kb, name, f, v): kb[name].value = v; kb[name].keyframe_insert('value', frame=f)
for kb in (kA, kB):
    sk(kb, 'Thin', 1, 0.7); sk(kb, 'Thin', 560, 0.7); sk(kb, 'Thin', 620, 0.0)
    sk(kb, 'Thick', 1, 0.0); sk(kb, 'Thick', 1200, 0.0); sk(kb, 'Thick', 1252, 1.0)
    sk(kb, 'Contract', 1, 0); sk(kb, 'Stretch', 1, 0)
# B6: one at a time; then alternate
def cycle(f0, f1, period):
    f = f0; a_turn = True
    while f + period <= f1:
        ka, kb_ = (kA, kB) if a_turn else (kB, kA)
        sk(ka, 'Contract', f, 0); sk(kb_, 'Stretch', f, 0)
        sk(ka, 'Contract', f + period * 0.45, 1); sk(kb_, 'Stretch', f + period * 0.45, 1)
        sk(ka, 'Contract', f + period, 0); sk(kb_, 'Stretch', f + period, 0)
        f += period; a_turn = not a_turn
cycle(800, 970, 60)          # contracted f823 (A), stretch of B peaks ~f827..; second cycle B contracts, A stretches
cycle(973, 1380, 16)          # time-lapse: fast pumping, keeps going on its own in B8
# robot strips in the macro (B4): muscle glow pulse at 'living muscle' f451-476 via the strip material copy
def own_mat(o):
    m = o.data.materials[0].copy(); o.data.materials[0] = m; return m
def glow(o, keys):
    m = own_mat(o); p = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in keys: p.default_value = v; p.keyframe_insert('default_value', frame=f)
glow(ob('Robot_Strip'), [(1, 0), (448, 0), (458, 1.2), (480, 0.6), (530, 0.2), (1700, 0.2), (1716, 1.0), (1745, 1.0), (1760, 0.2), (1935, 0.2), (1945, 1.1), (1975, 0.3)])
glow(SA, [(1, 0), (590, 0), (598, 1.0), (625, 0.15), (820, 0.15), (826, 0.8), (860, 0.15), (1205, 0.15), (1220, 0.9), (1260, 0.3)])
glow(SB, [(1, 0), (602, 0), (610, 1.0), (635, 0.15), (880, 0.15), (886, 0.8), (930, 0.15), (1205, 0.15), (1220, 0.9), (1260, 0.3)])
# ---- B9: the trained strip, carried in the tweezer tips, lands on the build robot at f1470
BST = ob('Build_Strip')
for _n in ('Build_Strip', 'Robot_Strip'):
    _k = ob(_n).data.shape_keys.key_blocks['Thick']; _k.value = 1.0 if _n == 'Build_Strip' else 0.9
    _k.keyframe_insert('value', frame=1)
key_hide(BST, 1, True); key_hide(BST, 1470, False)
key_hide(LS, 1, True); key_hide(LS, 1388, False); key_hide(LS, 1470, True)
# ---- ring pops (highlight devices): lime torus rings that scale in and out at named objects
M_RING = base and emit_mat('RingLime', LIME, 4.0)
def ring(name, loc, r, f0, f1, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.06, location=loc, rotation=rot, major_segments=64, minor_segments=8)
    o = bpy.context.object; o.name = name; o.data.materials.append(M_RING)
    if parent: o.parent = parent; o.location = loc
    for f, s in ((1, 0.01), (f0, 0.01), (f0 + 8, 1.12), (f0 + 12, 1.0), (f1 - 8, 1.0), (f1, 0.01)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    key_hide(o, 1, True); key_hide(o, f0, False); key_hide(o, f1 + 1, True)
    return o
# v204 (client Dec 28): NO rings. The named subject's OWN outline glows neon (facing-based rim emission), fade in/out ~0.3 s (18 f).
def neon(names, windows, col='#C8FF4A', peak=30.0):
    done = {}
    for nm in names:
        o = ob(nm)
        for i, sl in enumerate(o.material_slots):
            m = sl.material
            if m is None: continue
            key = (m.name, nm)
            m2 = m.copy(); sl.link = 'OBJECT'; o.material_slots[i].material = m2
            N = m2.node_tree.nodes; L = m2.node_tree.links
            outn = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
            src = outn.inputs['Surface'].links[0].from_socket
            lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
            pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0; L.new(lw.outputs['Facing'], pw.inputs[0])
            em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(col), 1)
            st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.name = 'NEON'; L.new(pw.outputs[0], st.inputs[0])
            L.new(st.outputs[0], em.inputs['Strength'])
            ad = N.new('ShaderNodeAddShader'); L.new(src, ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], outn.inputs['Surface'])
            v = st.inputs[1]
            v.default_value = 0.0; v.keyframe_insert('default_value', frame=1)
            for f0, f1 in windows:
                for f, val in ((f0, 0.0), (f0 + 18, peak), (f1 - 18, peak), (f1, 0.0)):
                    v.default_value = val; v.keyframe_insert('default_value', frame=f)
neon(['Robot_Body'], [(150, 200), (1826, 1884)])
neon(['MotorCan', 'MotorCap'], [(312, 362)])
neon(['Robot_TailL', 'Robot_TailR'], [(368, 440)])
neon(['StripA'], [(590, 650)]); neon(['StripB'], [(598, 658)])
neon(['FramePostL', 'FramePostR'], [(729, 790)])
neon(['Build_TailL', 'Build_TailR'], [(1544, 1620)])
neon(['Button', 'ButtonRing'], [(1649, 1700)])
# ---- motor greys out (it is NOT used): a dim red cross-out is text-free: the ring turns red for the 'instead' beat
# ---- button press, lamp, cable pulse, electrode sparks, robot turns
BTN.keyframe_insert('location', frame=1650); z0 = BTN.location.z
BTN.location.z = z0 - 0.005; BTN.keyframe_insert('location', frame=1654); BTN.keyframe_insert('location', frame=1662)
BTN.location.z = z0; BTN.keyframe_insert('location', frame=1667)
lm = ob('Lamp').data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 0), (1653, 0), (1655, 8), (1795, 8), (1796, 3), (FEND, 3)): lm.default_value = v; lm.keyframe_insert('default_value', frame=f)
M_PULSE = emit_mat('Pulse', '#7FF6FF', 25.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(0, 0, 0)); pulse = bpy.context.object; pulse.name = 'CablePulse'
pulse.data.materials.append(M_PULSE)
fp = pulse.constraints.new('FOLLOW_PATH'); fp.target = ob('Cable'); fp.use_fixed_location = True
for f, v in ((1, 0.0), (1655, 0.0), (1700, 1.0), (1716, 0.0), (1745, 1.0)): fp.offset_factor = v; fp.keyframe_insert('offset_factor', frame=f)
key_hide(pulse, 1, True); key_hide(pulse, 1655, False); key_hide(pulse, 1746, True)
for nm in ('Robot_Electrode-1', 'Robot_Electrode1'):
    m = own_mat(ob(nm)); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*srgb('#7FF6FF'), 1)
    for f, v in ((1, 0), (1698, 0), (1702, 6), (1712, 0.5), (1714, 6), (1722, 0.5), (1741, 6), (1750, 0.5), (1800, 4), (FEND, 4)):
        p.inputs['Emission Strength'].default_value = v; p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
for nm in ('FieldPlate-1', 'FieldPlate1'):
    m = own_mat(ob(nm)); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*srgb('#7FF6FF'), 1)
    for f, v in ((1, 0), (1700, 0), (1704, 1.5), (1730, 0.3), (1741, 1.5), (1760, 0.3), (1800, 1.2), (FEND, 1.2)):
        p.inputs['Emission Strength'].default_value = v; p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
# ---- B7 time-lapse: clock hands spin, pad pages flip over the binding (one per 'day'), daylight shifts on the wall
def spin(o, f0, f1, turns):
    o.rotation_mode = 'XYZ'; r0 = o.rotation_euler.y
    o.keyframe_insert('rotation_euler', index=1, frame=f0); o.rotation_euler.y = r0 - turns * 2 * math.pi
    o.keyframe_insert('rotation_euler', index=1, frame=f1); set_interp(o, 'LINEAR')
for o in ob('wall_clock').children:
    if 'minute' in o.name: spin(o, 973, 1252, 84)
    elif 'hours' in o.name: spin(o, 973, 1252, 7)
    elif 'second' in o.name: spin(o, 1, FEND, 34.0 / 60 * 4)
for i in range(6):
    pv = ob(f'PagePiv{i}'); f0 = 990 + i * 30
    pv.keyframe_insert('rotation_euler', index=0, frame=f0)
    pv.rotation_euler.x = math.radians(-12 - 205); pv.keyframe_insert('rotation_euler', index=0, frame=f0 + 14)
    pv.rotation_euler.x = math.radians(-12 - 192); pv.keyframe_insert('rotation_euler', index=0, frame=f0 + 20)
# ======================================================================= camera
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camera.py')).read())
# ======================================================================= look: richer set colours (style gate) + moderate grade (skin untouched)
def brick_cols(mn, c1, mortar):
    m = bpy.data.materials[mn]
    for n in m.node_tree.nodes:
        if n.type == 'TEX_BRICK':
            n.inputs['Color1'].default_value = (*srgb(c1), 1); n.inputs['Color2'].default_value = (*[c * 0.9 for c in srgb(c1)], 1)
            n.inputs['Mortar'].default_value = (*srgb(mortar), 1)
brick_cols('WallTile', '#18AEBB', '#DDF3F4'); brick_cols('WallTile2', '#1596A3', '#DDF3F4')
bpy.data.materials['Floor'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#3F8C96'), 1)
bpy.data.materials['GelTank'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#46D3DB'), 1)
bpy.data.materials['Ceiling'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#BFEFF2'), 1)
def tint_obj_mats(prefix, hexc, fac):
    done = set()
    for o in bpy.data.objects:
        if not o.name.startswith(prefix) or o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m or m.name in done or not m.use_nodes: continue
            done.add(m.name); P_ = m.node_tree.nodes.get('Principled BSDF')
            if not P_ or not P_.inputs['Base Color'].links: continue
            src = P_.inputs['Base Color'].links[0].from_socket
            mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = fac
            mx.inputs[7].default_value = (*srgb(hexc), 1); m.node_tree.links.new(src, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], P_.inputs['Base Color'])
tint_obj_mats('metal_office_desk', '#3D86D6', 0.9)
# v205: the tank walls read as clear glass (the fresnel gloss reflected his shirt as a yellow-green pane): white transparency, weak gloss
for _n in bpy.data.materials['TankGlass'].node_tree.nodes:
    if _n.type == 'MATH' and _n.operation == 'MULTIPLY': _n.inputs[1].default_value = 0.06
for mn, hc in (('TankGlass', '#FFFFFF'), ('WaterSurf', '#EAFBFC')):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == 'BSDF_TRANSPARENT': n.inputs['Color'].default_value = (*srgb(hc), 1)
sc.render.compositor_device = 'CPU'
ng = bpy.data.node_groups.new('Grade', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
_ri = ng.nodes.new('CompositorNodeRLayers'); _go = ng.nodes.new('NodeGroupOutput')
_hs = ng.nodes.new('CompositorNodeHueSat'); _bc = ng.nodes.new('CompositorNodeBrightContrast')
ng.links.new(_ri.outputs['Image'], _hs.inputs['Image']); ng.links.new(_hs.outputs['Image'], _bc.inputs['Image']); ng.links.new(_bc.outputs['Image'], _go.inputs[0])
_hs.inputs['Saturation'].default_value = 1.25; _bc.inputs['Contrast'].default_value = 22
# v204: MAIN's hair reads near-black (client): darker base, little sheen
_hm = bpy.data.materials['Main_Hair']; _hp = _hm.node_tree.nodes['Principled BSDF']
_hmix = _hp.inputs['Base Color'].links[0].from_node
_dk = _hm.node_tree.nodes.new('ShaderNodeHueSaturation'); _dk.inputs['Value'].default_value = 0.42
_hm.node_tree.links.new(_hp.inputs['Base Color'].links[0].from_socket, _dk.inputs['Color']); _hm.node_tree.links.new(_dk.outputs['Color'], _hp.inputs['Base Color'])
_hp.inputs['Sheen Weight'].default_value = 0.08; _hp.inputs['Specular IOR Level'].default_value = 0.35
# v205: no white teeth block in the mouth: ivory-grey, rough teeth (they sit in shadow under the moustache)
for _tn in ('Main_TeethUpper', 'Main_TeethLower'):
    for _sl in ob(_tn).material_slots:
        _tp = _sl.material.node_tree.nodes.get('Principled BSDF')
        if _tp:
            if _tp.inputs['Base Color'].links:
                _hs = _sl.material.node_tree.nodes.new('ShaderNodeHueSaturation'); _hs.inputs['Value'].default_value = 0.32
                _sl.material.node_tree.links.new(_tp.inputs['Base Color'].links[0].from_socket, _hs.inputs['Color']); _sl.material.node_tree.links.new(_hs.outputs['Color'], _tp.inputs['Base Color'])
            else:
                _tp.inputs['Base Color'].default_value = (0.32, 0.29, 0.26, 1)
            _tp.inputs['Roughness'].default_value = 0.6; _tp.inputs['Specular IOR Level'].default_value = 0.2
# v204: no DA KRAS FILMS logo anywhere in the picture (client, Dec 28)
for _n in ('LogoBox', 'LogoMug'):
    ob(_n).hide_render = True; ob(_n).hide_viewport = True
# ======================================================================= render settings
r = sc.render
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = 0.35
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.7
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = '//render/f_'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
# VO strip
sc.sequence_editor_create()
vo = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'WTF-010_v205_VO.mp3')
s = sc.sequence_editor.strips.new_sound('VO', vo, 1, 1) if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences.new_sound('VO', vo, 1, 1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('FILM_SAVED', OUT)
