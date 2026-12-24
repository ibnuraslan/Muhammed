"""WTF-014 v202 stage 2: the film. blender -b set.blend --python film.py -- MAIN_RIG.blend OUT.blend
Timed to the client VO (34.51 s, words in vo.words.json): beat frames = 1 + round(s * 60)."""
import bpy, math, sys, os
from mathutils import Vector as V, Euler, Matrix, Quaternion
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from lib import *
import char
A = sys.argv[sys.argv.index('--') + 1:]
RIG, OUT = A[0], A[1]
sc = bpy.context.scene; OB = bpy.data.objects
FEND = 2230   # v202: 35.15 s film + 2 s end card (credits overlay in assemble)
sc.frame_start, sc.frame_end = 1, FEND
sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
P = 'mixamorig:'

# ------------------------------------------------------------------ world + lights (bright high key, cool fill, warm key)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb('#BFE6EC'), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
def light(name, kind, loc, tgt, energy, col='#FFFFFF', size=1.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = srgb(col)
    if kind == 'AREA': l.size = size
    o = OB.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light('KeyA', 'AREA', (-0.4, -1.4, 2.6), (-1.2, 0.7, 0.9), 420, '#FFF0DD', 2.4)
light('FillA', 'AREA', (-2.8, -1.0, 1.8), (-1.4, 0.7, 1.0), 150, '#DDF4FF', 2.4)
light('KeyB', 'AREA', (1.2, -0.8, 2.6), (2.0, 1.0, 1.3), 380, '#FFF0DD', 2.2)
light('FillB', 'AREA', (3.2, -0.6, 1.6), (2.2, 1.0, 1.3), 140, '#DDF4FF', 2.0)
light('RimB', 'AREA', (2.6, 1.45, 2.4), (2.5, 0.9, 1.5), 140, '#BFF6FF', 1.0)
light('Ceil', 'AREA', (0.0, 0.2, 2.9), (0.0, 0.2, 0.0), 220, '#FFFFFF', 5.0)
light('TrayTop', 'AREA', (1.45, 0.75, 1.55), (1.45, 1.2, 0.92), 60, '#FFFFFF', 0.6)
light('FaceBoy', 'AREA', (-1.05, 0.25, 1.6), (-1.35, 0.7, 0.95), 50, '#FFF4E8', 0.8)

# ------------------------------------------------------------------ MAIN (doctor)
C_M = coll('CAST')
root, rig, body = char.append_grafter(RIG, C_M)
T = char.add_ik(rig, C_M)
# v202: MAIN's hair is his usual DARK brown (it read grey under the bright cool key + grade): darken + warm, less sheen
_hm = bpy.data.materials['Main_Hair']; _P = _hm.node_tree.nodes['Principled BSDF']; _L = _hm.node_tree.links
_src = _P.inputs['Base Color'].links[0].from_socket
_mx = _hm.node_tree.nodes.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs['Factor'].default_value = 1.0
_mx.inputs[7].default_value = (*srgb('#4A3528'), 1); _L.new(_src, _mx.inputs[6]); _L.new(_mx.outputs[2], _P.inputs['Base Color'])
_P.inputs['Specular IOR Level'].default_value = 0.2; _P.inputs['Coat Weight'].default_value = 0.0
for s in 'RL': T[s][0].rotation_mode = 'QUATERNION'
bpy.context.view_layer.update()
# positions: A (CT, behind the couch, facing -Y) f1-305 ; B (beside the monitor bench, facing -X toward the screen) f306-
YAW_B = 168
char.root_keys(root, [(1, -0.88, 1.30, -90), (308, 2.58, 1.02, YAW_B)])
def rmat(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return rig.matrix_world.copy()
RREST = {}
sc.frame_set(1); bpy.context.view_layer.update()
for s, S in (('R', 'Right'), ('L', 'Left')):
    RREST[s] = (rig.matrix_world @ rig.pose.bones[P + S + 'Hand'].matrix).to_3x3()
def hand(side, f, loc, R, pole, infl=1.0):
    tg, po, ik, cr = T[side]
    tg.location = loc; tg.rotation_quaternion = R.to_quaternion(); po.location = pole
    tg.keyframe_insert('location', frame=f); tg.keyframe_insert('rotation_quaternion', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f); cr.influence = infl; cr.keyframe_insert('influence', frame=f)
def ik_off(side, f):
    tg, po, ik, cr = T[side]; ik.influence = 0; cr.influence = 0; ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
for s in 'RL': ik_off(s, 1)
def aim(side, d, yaw_world, roll=0.0):
    """hand rotation: the rest hand (A-pose, at the A position) re-aimed so its finger axis (local Y) points along d."""
    R0 = Matrix.Rotation(math.radians(yaw_world + 90), 3, 'Z') @ RREST[side]      # rest at yaw -90 -> rotate to the current yaw
    y = R0 @ V((0, 1, 0)); q = y.rotation_difference(V(d).normalized())
    return Matrix.Rotation(math.radians(roll), 3, V(d).normalized()) @ q.to_matrix() @ R0
REL = {'RightForeArm': (0, 0, 16), 'LeftForeArm': (0, 0, 16)}
def pose(f, spine=0, spine1=0, head_yaw=0, head_pitch=0, neck_pitch=0):
    d = {'Spine': (spine, 0, 0), 'Spine1': (spine1, 0, 0), 'Spine2': (spine1 * 0.5, 0, 0), 'Neck': (neck_pitch, head_yaw * 0.35, 0),
         'Head': (head_pitch, head_yaw * 0.65, 0)}
    d.update(REL); char.key_pose(rig, f, d)
def fingers(f, preset):
    for s in 'RL': char.grip(rig, f, s, preset)
fingers(1, 'relaxed')
# A: concerned lean over the couch, looking down at the boy, small head moves (every ~0.6 s)
pose(1, 14, 6, 10, 18); pose(40, 18, 8, 14, 22); pose(80, 20, 9, 6, 24); pose(120, 19, 8, 12, 20); pose(160, 14, 6, 18, 14)
pose(200, 8, 4, 30, 8); pose(240, 8, 4, 38, 6); pose(280, 8, 4, 30, 4); pose(305, 8, 4, 30, 4)
# B: at the screen. right hand points at the screen (f548-700), left open palm toward the screen (f1165-1265),
#    right fingertip tap on the console pad (f1560-1600)
pose(306, 4, 2, -8, -6); pose(340, 6, 3, -12, -8); pose(380, 8, 4, -16, -10); pose(420, 10, 5, -6, -6); pose(470, 8, 4, -14, -10)
pose(520, 6, 3, -10, -8); pose(600, 6, 3, -16, -10); pose(660, 8, 4, -10, -6); pose(720, 14, 6, -20, 18); pose(800, 18, 8, -24, 24)
pose(880, 19, 8, -18, 24); pose(940, 18, 8, -24, 22); pose(1000, 19, 8, -18, 24); pose(1060, 18, 8, -22, 24); pose(1120, 10, 4, -12, 4)
pose(1170, 6, 3, -14, -8); pose(1230, 6, 3, -10, -6); pose(1290, 6, 3, -16, -8); pose(1350, 6, 3, -12, -10); pose(1410, 8, 3, -6, -4)
pose(1440, 9, 4, 4, 8); pose(1455, 9, 4, 4, -2); pose(1470, 9, 4, 4, 8); pose(1485, 9, 4, 4, -2)      # two nods
pose(1500, 4, 2, 28, 2); pose(1540, 4, 2, 32, 4); pose(1565, 14, 6, 10, 18); pose(1600, 14, 6, 6, 16); pose(1640, 6, 3, -12, -8)
pose(1700, 6, 3, -16, -10); pose(1760, 4, 2, -10, -8); pose(1820, 2, 1, -14, -10); pose(1880, 2, 1, -8, -10); pose(1930, 2, 1, -16, -8)
pose(1980, 3, 1, -10, -8); pose(2030, 4, 2, 10, 0); pose(FEND, 4, 2, 16, 2)
sc.frame_set(400); bpy.context.view_layer.update()
RW = rig.matrix_world
SHR = RW @ rig.pose.bones[P + 'RightArm'].head; SHL = RW @ rig.pose.bones[P + 'LeftArm'].head
SCR = V((1.6, 1.50, 1.70))
fwd = V((math.cos(math.radians(YAW_B)), math.sin(math.radians(YAW_B)), 0)); right = V((fwd.y, -fwd.x, 0))
# point (right)
dP = (SCR + V((0, 0, 0.25)) - SHR).normalized(); HP = SHR + dP * 0.42
poleR = SHR + right * 0.45 - fwd * 0.25 - V((0, 0, 0.35))
hand('R', 540, SHR + V((0, 0, -0.50)) + fwd * 0.08, aim('R', V((0, 0, -1)), YAW_B), poleR, 0.0)
hand('R', 556, HP, aim('R', dP, YAW_B, 0), poleR, 1.0)
hand('R', 690, HP + V((0, 0, -0.01)), aim('R', dP, YAW_B, 0), poleR, 1.0)
hand('R', 712, SHR + V((0, 0, -0.50)) + fwd * 0.08, aim('R', V((0, 0, -1)), YAW_B), poleR, 0.0)
char.grip(rig, 540, 'R', 'relaxed'); char.grip(rig, 552, 'R', 'flat'); char.grip(rig, 694, 'R', 'flat'); char.grip(rig, 712, 'R', 'relaxed')
# open palm (left) toward the screen, hand out in front-left, palm up-and-forward
dO = (SCR - SHL).normalized(); HO = SHL + (dO * 0.6 + fwd * 0.6 - right * 0.3).normalized() * 0.36 + V((0, 0, -0.14))
poleL = SHL - right * 0.45 - fwd * 0.2 - V((0, 0, 0.35))
# console tap (right index on the pad)
PAD = OB['ConsolePad'].matrix_world.translation.copy()
dh = (PAD - SHR); dh.z = 0; dh = dh.normalized()
HT = PAD + V((0, 0, 0.028)) - dh * 0.085          # palm centre over the pad (flat-palm press, WTF-010 method)
dT = dh + V((0, 0, -0.18))
hand('R', 1548, SHR + V((0, 0, -0.50)) + fwd * 0.08, aim('R', V((0, 0, -1)), YAW_B), poleR, 0.0)
hand('R', 1572, HT + V((0, 0, 0.05)), aim('R', dT, YAW_B, 0), poleR, 1.0)
hand('R', 1588, HT, aim('R', dT, YAW_B, 0), poleR, 1.0)
hand('R', 1594, HT, aim('R', dT, YAW_B, 0), poleR, 1.0)
hand('R', 1606, HT + V((0, 0, 0.06)), aim('R', dT, YAW_B, 0), poleR, 1.0)
hand('R', 1628, SHR + V((0, 0, -0.50)) + fwd * 0.08, aim('R', V((0, 0, -1)), YAW_B), poleR, 0.0)
char.grip(rig, 1548, 'R', 'relaxed'); char.grip(rig, 1570, 'R', 'flat'); char.grip(rig, 1610, 'R', 'flat'); char.grip(rig, 1628, 'R', 'relaxed')
fingers(FEND, 'relaxed')
# face (softened: 'focus'/'concentrate' read angry and bared teeth in the stills)
char.EXPR['focus'] = {'brows_down': 0.12, 'brows_up': 0.15}
char.EXPR['concentrate'] = {'brows_up': 0.3}
char.EXPR['knowing'] = {'brows_up': 0.45}
char.EXPR['hopeful'] = {'brows_up': 0.55, 'brows_sad': 0.15}
char.EXPR['aha'] = {'brows_up': 0.9, 'eyes_wide': 0.45, 'vis_O': 0.15}
char.EXPR['awe_smile'] = {'surprised': 0.45, 'happy': 0.35, 'brows_up': 0.6}
char.EXPR['warm'] = {'happy': 0.45}
char.face_beats(body, [(1, 'hopeful', 8), (60, 'focus', 12), (130, 'hopeful', 10), (200, 'focus', 10), (300, 'concentrate', 8),
    (360, 'aha', 8), (380, 'awe', 8), (440, 'focus', 10), (540, 'concentrate', 8), (575, 'knowing', 8), (640, 'focus', 10),
    (700, 'concentrate', 10), (775, 'aha', 8), (887, 'awe', 8), (939, 'aha', 8), (973, 'awe_smile', 8), (1059, 'awe', 8),
    (1120, 'focus', 10), (1220, 'knowing', 10), (1297, 'concentrate', 8), (1344, 'aha', 8), (1398, 'focus', 8), (1440, 'hopeful', 10),
    (1500, 'concentrate', 8), (1530, 'knowing', 8), (1574, 'focus', 8), (1640, 'concentrate', 10), (1709, 'aha', 8), (1767, 'awe', 8),
    (1820, 'focus', 10), (1878, 'aha', 6), (1926, 'awe', 6), (1967, 'aha', 6), (2024, 'awe_smile', 8), (2060, 'warm', 12)], FEND)
char.blinks(body, [70, 170, 250, 350, 470, 610, 730, 850, 1000, 1110, 1250, 1380, 1520, 1650, 1800, 1910, 2050])

# ------------------------------------------------------------------ couch slide + gantry glow + boy head + breathing
COUCH = OB['COUCH']
def kloc(o, f, loc, interp='BEZIER'):
    o.location = loc; o.keyframe_insert('location', frame=f)
for f, x in ((1, 0.0), (178, 0.0), (292, -1.15), (1890, -1.15), (1985, 0.0), (FEND, 0.0)): kloc(COUCH, f, (x, 0, 0))
rgm = bpy.data.materials['RingGlow'].node_tree.nodes['E']
for f, v in ((1, 0.4), (205, 0.4), (230, 4.0), (300, 4.0), (330, 0.6), (FEND, 0.6)):
    rgm.inputs['Strength'].default_value = v; rgm.inputs['Strength'].keyframe_insert('default_value', frame=f)
BR = OB['Boy_Rig']; BR.pose.bones['Head'].rotation_mode = 'XYZ'; BR.pose.bones['Neck'].rotation_mode = 'XYZ'
def bhead(f, turn, nod, tilt=0):
    """turn: + toward camera (-Y side) ; nod: + chin to chest ; Head bone local Y runs up the body (lying: along -X)."""
    for bn, k in (('Neck', 0.4), ('Head', 0.6)):
        pb = BR.pose.bones[bn]; pb.rotation_euler = (math.radians(nod * k), math.radians(turn * k), math.radians(tilt * k))
        pb.keyframe_insert('rotation_euler', frame=f)
for f, tu, no, ti in ((1, -10, 6, 0), (22, 4, 10, 6), (45, 14, 4, 0), (80, -18, 6, -4), (125, -26, 6, 0), (170, -20, 6, 0), (230, -8, 4, 0),
                      (290, -6, 4, 0), (1880, -6, 4, 0), (1990, 0, 4, 0), (2040, 10, 6, 0), (2080, 22, 5, 3), (FEND, 26, 5, 3)):
    bhead(f, tu, no, ti)
bk = OB['Blanket'].data.shape_keys.key_blocks['Breath']
for i in range(0, FEND + 60, 50):
    bk.value = 0.0; bk.keyframe_insert('value', frame=i + 1); bk.value = 1.0; bk.keyframe_insert('value', frame=i + 26)

# ------------------------------------------------------------------ screen graphics timeline
SW, SH = 0.78, 1.04
def S(n): return OB['S_' + n]
def fade(n, keys):
    nd = S(n).active_material.node_tree.nodes['Fade']
    for f, v in keys: nd.outputs[0].default_value = v; nd.outputs[0].keyframe_insert('default_value', frame=f)
BASE = {}
for o in OB:
    if o.name.startswith('S_'): BASE[o.name] = o.location.copy()
def place(n, f, px, py, s=1.0):
    """position a layer so the old-layout image point (800,600) lands at image point (px,py) (old 1600x1200 coords)."""
    o = S(n); b = BASE[o.name]
    o.location = b + V(((px - 800) / 1200 * SW, 0, -(py - 600) / 1600 * SH)); o.scale = (s * SW, s * SH, 1)
    o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
def ring(f, px, py, s0, s1, dur=26):
    place('g_ring', f - 1, px, py, s0 * 0.6); fade('g_ring', [(f - 1, 0.0)])
    place('g_ring', f, px, py, s0); place('g_ring', f + 6, px, py, s1); place('g_ring', f + dur, px, py, s1 * 1.08)
    fade('g_ring', [(f, 1.0), (f + 10, 1.0), (f + dur, 0.0)])
fade('g_ring', [(1, 0.0)])
# G1 body + second skeleton (scan result appears as the couch stops; skeleton lights on "skeleton" f381)
fade('g1_body', [(1, 0.0), (300, 0.0), (318, 1.0), (500, 1.0), (514, 0.0)])
fade('g1_skel', [(1, 0.0), (368, 0.0), (381, 1.0), (500, 1.0), (514, 0.0)])
ring(381, 800, 650, 0.10, 0.22)
# G2 gut + mass + 14 cm bar ; the mass lifts out ("removed") ; ring on the intestines
fade('g2_gut', [(1, 0.0), (504, 0.0), (520, 1.0), (1128, 1.0), (1144, 0.0)])
fade('g2_mass', [(1, 0.0), (504, 0.0), (520, 1.0), (1128, 1.0), (1144, 0.0)])
place('g2_mass', 1, 1080, 620, 0.8); place('g2_mass', 528, 1080, 620, 0.8); place('g2_mass', 548, 1080, 600, 0.88)   # "removed": it rises
place('g2_mass', 640, 1080, 600, 0.88); place('g2_mass', 690, 1150, 330, 0.95); place('g2_mass', 1144, 1150, 330, 0.95)
fade('g2_bar', [(1, 0.0), (570, 0.0), (574, 1.0), (720, 1.0), (735, 0.0)])
place('g2_bar', 1, 1080, 690, 0.02)
o = S('g2_bar')
for f, sx in ((572, 0.02), (607, 0.46), (720, 0.46)):
    o.location = BASE[o.name] + V(((1080 - 800) / 1200 * SW - 0.0, 0, -(690 - 600) / 1600 * SH)); o.scale = (sx * SW, 0.46 * SH, 1)
    o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
ring(633, 1080, 600, 0.20, 0.36)      # "mass"
ring(693, 760, 720, 0.45, 0.62)       # "intestines"
# G3 womb + twins
for n in ('g3_womb', 'g3_beanA', 'g3_beanB'): fade(n, [(1, 0.0), (1130, 0.0), (1146, 1.0), (1588, 1.0), (1604, 0.0)])
place('g3_beanA', 1, 760, 640, 1.0); place('g3_beanB', 1, 1010, 420, 1.0)
place('g3_beanB', 1350, 1010, 420, 1.0); place('g3_beanB', 1398, 790, 700, 0.62); place('g3_beanB', 1604, 790, 700, 0.62)
fade('g3_beanB', [(1398, 1.0), (1420, 0.55)])
ring(1297, 800, 620, 0.85, 1.0, 30)   # "womb"
ring(1344, 1010, 400, 0.22, 0.34)     # "twin"
ring(1398, 780, 640, 0.42, 0.55)      # "trapped"
# G4 DNA (fake spin by scale X) -> tumour grows ; ring on "tumor"
fade('g4_dna', [(1, 0.0), (1590, 0.0), (1606, 1.0), (1745, 1.0), (1762, 0.0)])
for i, f in enumerate(range(1590, 1764, 6)):
    o = S('g4_dna'); o.location = BASE[o.name]; o.scale = (SW * (0.35 + 0.65 * abs(math.cos(i * 0.35))), SH, 1)
    o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
fade('g4_tumor', [(1, 0.0), (1744, 0.0), (1752, 1.0)])
place('g4_tumor', 1, 800, 600, 0.01); place('g4_tumor', 1744, 800, 600, 0.05); place('g4_tumor', 1766, 800, 600, 0.82); place('g4_tumor', 1774, 800, 600, 0.75)
place('g4_tumor', FEND, 800, 600, 0.78)
ring(1767, 800, 600, 0.55, 0.75)
# G5 icons pop around the tumour on each word
for n, f, px, py in (('g5_tooth', 1878, 520, 250), ('g5_hair', 1926, 1080, 250), ('g5_limb', 1967, 520, 960), ('g5_skel', 2024, 1080, 960)):
    fade(n, [(1, 0.0), (f - 1, 0.0), (f, 1.0)])
    place(n, 1, px, py, 0.01); place(n, f - 1, px, py, 0.02); place(n, f + 6, px, py, 0.7); place(n, f + 12, px, py, 0.6); place(n, FEND, px, py, 0.62)
for o in OB:
    if o.name.startswith('S_') and o.animation_data: set_interp(o, 'LINEAR')

# ------------------------------------------------------------------ tray pulses (limbs f887, hair f939, nails f973, spine f1059)
for n, f in (('PulseLimb', 887), ('PulseHair', 939), ('PulseNails', 973), ('PulseSpine', 1059)):
    o = OB[n]; key_hide(o, 1, True); key_hide(o, f, False); key_hide(o, f + 30, True)
    for ff, s in ((f, 0.5), (f + 7, 1.15), (f + 30, 1.25)): o.scale = (s, s, s); o.keyframe_insert('scale', frame=ff)

# ------------------------------------------------------------------ camera
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camera.py')).read())

# ------------------------------------------------------------------ render settings (farm) + VO strip
cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'CPU'
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 24
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.render.simplify_subdivision = 2
sc.render.use_motion_blur = False
sc.render.compositor_device = 'CPU'
ng = bpy.data.node_groups.new('Grade', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
_ri = ng.nodes.new('CompositorNodeRLayers'); _go = ng.nodes.new('NodeGroupOutput')
_hs = ng.nodes.new('CompositorNodeHueSat'); _bc = ng.nodes.new('CompositorNodeBrightContrast')
ng.links.new(_ri.outputs['Image'], _hs.inputs['Image']); ng.links.new(_hs.outputs['Image'], _bc.inputs['Image']); ng.links.new(_bc.outputs['Image'], _go.inputs[0])
_hs.inputs['Saturation'].default_value = 1.3; _bc.inputs['Contrast'].default_value = 18
sc.view_settings.view_transform = 'AgX'
for lk in ('AgX - Punchy', 'Punchy'):
    try: sc.view_settings.look = lk; break
    except Exception: pass
print('LOOK', sc.view_settings.look)
sc.view_settings.exposure = -0.75
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/f_'
if not sc.sequence_editor: sc.sequence_editor_create()
vo = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'WTF-014_v202_VO.mp3')
try:
    sc.sequence_editor.strips.new_sound('VO', os.path.abspath(vo), 1, 1)
except Exception as e:
    sc.sequence_editor.sequences.new_sound('VO', os.path.abspath(vo), 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
