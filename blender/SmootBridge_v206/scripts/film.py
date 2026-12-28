"""C29 SmootBridge v201, stage 2: the film. Opens set.blend, adds MAIN (Oliver Smoot), YOUNG A + B, props, traffic,
the stack of Smoots, devices, the grade and the camera, and saves film.blend.
blender -b set.blend --python film.py -- MAIN_RIG.blend YOUNG_RIG.blend OUT.blend
Shot table (60 fps, plan blender/director/plans/SmootBridge_v201_PLAN.md)."""
import bpy, sys, os, math, random, json, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import body as BD, poses as PS, hands_face as HF, hairfix
A_ = sys.argv[sys.argv.index('--') + 1:]
MAIN_RIG, YOUNG_RIG, OUT = A_[0], A_[1], A_[2]
FEND = 2820
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FEND
rnd = random.Random(29)
V = Vector
INFO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(OUT)), 'set_info.json')))
SMOOT = 1.70; END = INFO['END']; X0 = INFO['X0']
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_TR = coll('TRAFFIC')
SH = {1: (1, 121), 2: (122, 193), 3: (194, 316), 4: (317, 437), 5: (438, 558), 6: (559, 686), 7: (687, 818), 8: (819, 900),
      9: (901, 1063), 10: (1064, 1180), 11: (1181, 1373), 12: (1374, 1522), 13: (1523, 1704), 14: (1705, 1859), 15: (1860, 2016),
      16: (2017, 2255), 17: (2256, 2402), 18: (2403, 2564), 19: (2565, 2820)}
PROTO = {o.name: o for o in bpy.data.objects if o.name.startswith('PROTO_') or o.name.startswith('prop_')}

def emit_mat(name, col, strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(col), 1); e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m

def inst(proto_name, name, c, loc=(0, 0, 0), rz=0.0, s=1.0):
    p = bpy.data.objects[proto_name]
    o = bpy.data.objects.new(name, p.data); c.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s)
    for ch in p.children:
        cc = bpy.data.objects.new(name + '_' + ch.name, ch.data); c.objects.link(cc); cc.parent = o; cc.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
        cc.location = ch.location; cc.rotation_euler = ch.rotation_euler; cc.scale = ch.scale
    return o

def vis(objs, ranges):
    """visible only inside the given frame ranges (hide_render + hide_viewport keyed, LESSONS 2.14)"""
    objs = objs if isinstance(objs, (list, tuple)) else [objs]
    for o in objs:
        o.hide_render = True; o.hide_viewport = True
        o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
        for a, b in ranges:
            for f, h in ((a, False), (b + 1, True)):
                o.hide_render = h; o.hide_viewport = h
                o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        if o.animation_data and o.animation_data.action:
            for fc in iter_fcurves(o.animation_data.action):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ======================= actors =======================
class Actor:
    def __init__(self, blend, coll_name, new_name):
        with bpy.data.libraries.load(blend, link=False) as (s, d): d.collections = [coll_name]
        c = d.collections[0]; c.name = new_name; C_CH.children.link(c)
        self.coll = c
        self.rig = [o for o in c.objects if o.type == 'ARMATURE'][0]; self.rig.name = new_name + '_Rig'
        self.meshes = [o for o in c.objects if o.type == 'MESH']
        self.body = BD.Body(self.rig); self.keys = []; self.locks = []; self.grounds = []
    def key(self, f, pose, orient, hips, ik=None):
        p = dict(pose)
        if ik: p['_ik'] = ik
        self.keys.append((f, p, orient, V(hips)))
    def bake(self, f0, f1, report=None):
        return BD.bake(self.body, self.keys, f0, f1, self.locks, self.grounds, report=report)

MAINA = Actor(MAIN_RIG, 'Main', 'Smoot'); hairfix.apply()
for o in MAINA.meshes: o.name = o.name.replace('Main_', 'Smoot_')
MB = bpy.data.objects['Smoot_Body']
m = bpy.data.materials['Main_Shirt']
for n in m.node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)
YA = Actor(YOUNG_RIG, 'Young', 'YoungA')
YB = Actor(YOUNG_RIG, 'Young', 'YoungB')
# YOUNG B recolour: navy varsity jacket, bottle-green sweater (hue shift of the cream / red texture areas)
mB = YB.meshes[0].data.materials[0].copy(); mB.name = 'YoungB_Mat'; YB.meshes[0].data.materials[0] = mB
ntB = mB.node_tree; pB = [n for n in ntB.nodes if n.type == 'BSDF_PRINCIPLED'][0]
src = pB.inputs['Base Color'].links[0].from_socket
# texture-space mask (assets/young_b_recolour_mask.png: R = red sweater/jeans, G = cream jacket; large cloth islands only, so the
# skin, hands and face are never touched). Color blend keeps the folds and shading of the original texture.
mimg = bpy.data.images.load(os.path.join(HERE, '..', 'assets', 'young_b_recolour_mask.png')); mimg.colorspace_settings.name = 'Non-Color'
mt = ntB.nodes.new('ShaderNodeTexImage'); mt.image = mimg; mt.interpolation = 'Linear'
sepm = ntB.nodes.new('ShaderNodeSeparateColor'); ntB.links.new(mt.outputs['Color'], sepm.inputs[0])
navy = ntB.nodes.new('ShaderNodeMix'); navy.data_type = 'RGBA'; navy.blend_type = 'MULTIPLY'; ntB.links.new(sepm.outputs[1], navy.inputs[0])
ntB.links.new(src, navy.inputs[6]); navy.inputs[7].default_value = (*srgb('#3A5A9A'), 1)
grn = ntB.nodes.new('ShaderNodeMix'); grn.data_type = 'RGBA'; grn.blend_type = 'COLOR'; ntB.links.new(sepm.outputs[0], grn.inputs[0])
ntB.links.new(navy.outputs[2], grn.inputs[6]); grn.inputs[7].default_value = (*srgb('#1F7A45'), 1)
ntB.links.new(grn.outputs[2], pB.inputs['Base Color'])
for o in MAINA.meshes: o.pass_index = 30
YA.meshes[0].pass_index = 31; YB.meshes[0].pass_index = 31

# ======================= helpers for poses =======================
ST = PS.ORIENT_STAND; PR = PS.ORIENT_PRONE; TL = PS.ORIENT_TILT
G_STAND = ('heelR', 'heelL', 'ballR', 'ballL', 'toeR', 'toeL')
G_ALL = ('ballR', 'ballL', 'heelR', 'heelL', 'kneeR', 'kneeL', 'palmR', 'palmL', 'elbowR', 'elbowL', 'chest', 'toeR', 'toeL')
def hand_rot(side, fingers, palm_normal):
    """world rotation of a hand bone: Y along the fingers; right hand Z = back of the hand, left hand Z = palm side"""
    Y = V(fingers).normalized(); n = V(palm_normal).normalized()
    Z = (-n if side == 'R' else n); Z = (Z - Z.dot(Y) * Y).normalized(); X = Y.cross(Z)
    return Matrix((X, Y, Z)).transposed()
TIP_CHALK = V((0.045, 0.068, -0.022)); TIP_BRUSH = V((0.15, 0.068, -0.022))
RH_DRAW = None
def draw_rot():      # right hand: fingers forward-down toward -X, palm toward -Y -> bone X points down (the tool's tip)
    return hand_rot('R', (-1, 0, -0.35), (0, -1, 0))
def tool_wrist(T, tip, Rh=None):
    Rh = Rh or draw_rot(); return V(T) - Rh @ tip
LX = 1.45                 # MAIN lies along x = LX (sidewalk x 0..3.2, curb at 0)
LIE_L = 1.89             # MAIN's measured lying length (toe tips -> top of the head) in the sphinx pose
def lie_hips(k):          # lying position k: toes on y = k * LIE_L, head top on the chalk line k
    return k * LIE_L + 1.02
def chalk_line_y(k): return (k + 1) * LIE_L
def stand_hips_on(k): return chalk_line_y(k) + 0.07   # heels on chalk line k

# ======================= MAIN performance =======================
M = MAINA
HEADON = {}
def h(p=0, y=0, r=0): return (p, y, r)
# --- S01-S04 kneel-ready behind the "0" line, facing +Y (down the bridge)
KH = V((LX, -0.55, 0.6))
slap_hi = {'R': (V((LX + 0.24, -0.22, 0.22)), V((LX + 0.8, -0.4, 0.6)), hand_rot('R', (0, 1, -0.2), (0, 0, -1)), 1.0, 1.0)}
slap_lo = {'R': (V((LX + 0.24, -0.2, 0.062)), V((LX + 0.8, -0.4, 0.6)), hand_rot('R', (0, 1, 0), (0, 0, -1)), 1.0, 1.0)}
M.key(1, PS.squat(h(-25, 0, 0), lean=62), ST(90), KH, slap_hi)
M.key(4, PS.squat(h(-30, -4, 0), lean=62), ST(90), KH, slap_lo)
M.key(16, PS.squat(h(-30, -6, 2), lean=62), ST(90), KH, slap_lo)
M.key(30, PS.squat(h(4, 10, -3), lean=20), ST(90), KH, {'R': (V((LX + 0.26, -0.2, 0.55)), V((LX + 0.8, -0.6, 0.6)), None, 0.0, 0.0)})
M.key(48, PS.squat(h(0, 38, 4), lean=20), ST(90), KH)          # turns to the students behind-left
M.key(72, PS.squat(h(-4, 20, 0), lean=20), ST(90), KH)         # follows A's point
M.key(84, PS.squat(h(-8, -6, -2), lean=20), ST(90), KH)        # eyes down the bridge
M.key(110, PS.squat(h(-2, 8, 3), lean=20), ST(90), KH)
# S02 wide: looks down the bridge, squint
M.key(140, PS.squat(h(-10, -4, 0), lean=20), ST(90), KH); M.key(168, PS.squat(h(-6, 4, 2), lean=20), ST(90), KH)
# S03 watching the tape: head to his right (A kneels at his right), snort-laugh, headshake + "no" palm to the lens
M.key(200, PS.squat(h(10, -30, 0), lean=20), ST(90), KH); M.key(250, PS.squat(h(14, -34, -2), lean=20), ST(90), KH)
nopalm = lambda w: {'L': (V((LX - 0.1, 0.12, 0.9)), V((LX + 0.5, -0.9, 0.6)), hand_rot('L', (0.2, 0.3, 1), (1, 0.3, 0)), w, w)}
M.key(262, PS.squat(h(-6, -20, 4), lean=20), ST(90), KH, nopalm(0.0))
M.key(272, PS.squat(h(-2, -12, 0), lean=20), ST(90), KH, nopalm(1.0))
M.key(279, PS.squat(h(0, 12, 0), lean=20), ST(90), KH, nopalm(1.0))
M.key(286, PS.squat(h(0, -12, 0), lean=20), ST(90), KH, nopalm(1.0))
M.key(293, PS.squat(h(0, 10, 0), lean=20), ST(90), KH, nopalm(1.0))
M.key(305, PS.squat(h(4, -4, 3), lean=20), ST(90), KH, nopalm(0.0))
# S04 thumb-point at himself (2 cm gap), chin up, grin, waggle, determined, leans to the palms
thumb = lambda w: {'R': (V((LX + 0.14, -0.22, 1.28)), V((LX + 0.75, -0.7, 0.9)), hand_rot('R', (-0.5, -0.85, 0.1), (0, 0, -1)), w, w)}   # standing: index 12-15 cm in front of the chest
M.key(330, PS.stand(h(0, 10, 0)), ST(90), KH + V((0, 0.05, 0.35)), thumb(0.0))
M.key(348, PS.stand(h(-10, 0, 0)), ST(90), KH + V((0, 0.05, 0.35)), thumb(1.0))
M.key(395, PS.stand(h(-12, 4, 3)), ST(90), KH + V((0, 0.05, 0.35)), thumb(1.0))
M.key(410, PS.stand(h(-6, -3, -2)), ST(90), KH + V((0, 0.05, 0.35)), thumb(0.0))
M.key(428, PS.stand(h(6, 0, 0)), ST(90), KH + V((0, 0.05, 0.35)))
# --- S05 lowers: kneel -> all fours -> sphinx, feet on line 0, head toward +Y, face turned to the camera (his right = +X)
M.key(445, PS.squat(h(-8, 0, 0), lean=20), ST(90), KH)
M.key(470, PS.squat(h(4, 0, 0), lean=20), ST(90), KH + V((0, 0.15, 0)))
M.key(492, PS.allfours(h(0, -10, 0)), PR(90), V((LX, 0.95, 0.5)))
M.key(518, PS.sphinx(h(-18, -26, 0)), PR(90), V((LX, lie_hips(0), 0.2)))
M.grounds += [(G_STAND, 1, 455, 0.0), (G_ALL, 456, 700, 0.0)]
for f, hh in ((540, h(-22, -22, 3)), (575, h(-16, -18, 0)), (610, h(-20, -10, 0)), (648, h(-26, 18, 0)), (662, h(-30, 10, -4)), (680, h(-22, -20, 0))):
    M.key(f, PS.sphinx(hh), PR(90), V((LX, lie_hips(0), 0.2)))
# --- S07 push-up, kneel, stand, 3 steps to the line (heels on line 1)
M.key(690, PS.sphinx(h(-14, -10, 0)), PR(90), V((LX, lie_hips(0), 0.2)))
M.key(702, PS.pushup(h(-6, -8, 0)), TL(78, 90), V((LX, lie_hips(0) - 0.05, 0.6)))
M.key(714, PS.allfours(h(0, -6, 0)), PR(90), V((LX, 0.95, 0.5)))
M.key(727, PS.squat(h(-4, -6, 0), lean=20), ST(90), V((LX, 0.75, 0.6)))
M.key(742, PS.stand(h(-6, -10, 0)), ST(90), V((LX, 0.95, 0.95)))
M.grounds += [(G_STAND, 701 + 26, 745, 0.0)]
y1 = chalk_line_y(0)
M.key(752, PS.step('contact', 'L', h(4, 0, 0)), ST(90), V((LX, 1.15, 0.92)))
M.key(760, PS.step('pass', 'L', h(6, 0, 0)), ST(90), V((LX, 1.42, 0.95)))
M.key(768, PS.step('contact', 'R', h(8, 0, 0)), ST(90), V((LX, 1.68, 0.92)))
M.key(776, PS.step('pass', 'R', h(10, 0, 0)), ST(90), V((LX, 1.86, 0.95)))
M.key(786, PS.stand(h(16, -14, 0)), ST(90), V((LX, stand_hips_on(0), 0.95)))
M.key(812, PS.stand(h(4, -20, 0)), ST(90), V((LX, stand_hips_on(0), 0.95)))
M.grounds += [(G_STAND, 746, 822, 0.0)]
M.locks += [('ballL', 752, 766, 1.0), ('ballR', 768, 782, 1.0)]
# --- S08 routine drop: kneel -> all fours -> sphinx on line 1
M.key(826, PS.merge(PS.squat(h(0, -6, 0), lean=20), {'LeftArm': (8, -40, 0), 'RightArm': (-8, -40, 0)}), ST(90), V((LX, y1 + 0.45, 0.6)))
M.key(840, PS.allfours(h(-6, -12, 0)), PR(90), V((LX, lie_hips(1) - 0.05, 0.5)))
M.key(852, PS.sphinx(h(-22, -24, 0)), PR(90), V((LX, lie_hips(1), 0.2)))
for f, hh in ((870, h(-26, -26, 4)), (885, h(-20, -18, 0)), (898, h(-24, -24, 0))):
    M.key(f, PS.sphinx(hh), PR(90), V((LX, lie_hips(1), 0.2)))
M.grounds += [(G_ALL, 823, 900, 0.0)]
# --- S09 speed-ramped cycles (k = 1 -> 6), each shorter: sphinx -> push-up -> stand -> step -> drop -> sphinx(k+1)
f = 904; k = 1
for dur in (40, 26, 18):          # ends at f988, before the far-end teleport (f1003)
    t = lambda u: f + round(dur * u)
    M.key(t(0.0), PS.sphinx(h(-20, -20, 0)), PR(90), V((LX, lie_hips(k), 0.2)))
    M.key(t(0.22), PS.pushup(h(-8, -10, 0)), TL(78, 90), V((LX, lie_hips(k) - 0.05, 0.6)))
    M.key(t(0.42), PS.stand(h(-4, -8, 0)), ST(90), V((LX, lie_hips(k) - 0.05, 0.95)))
    M.key(t(0.62), PS.stand(h(6, -8, 0)), ST(90), V((LX, stand_hips_on(k), 0.95)))
    M.key(t(0.80), PS.allfours(h(-6, -10, 0)), PR(90), V((LX, lie_hips(k + 1) - 0.05, 0.5)))
    f = t(1.0); k += 1
M.key(f, PS.sphinx(h(-22, -24, 0)), PR(90), V((LX, lie_hips(k), 0.2)))
M.key(1001, PS.sphinx(h(-22, -20, 0)), PR(90), V((LX, lie_hips(k), 0.2)))
M.key(1002, PS.sphinx(h(-22, -20, 0)), PR(90), V((LX, lie_hips(k), 0.2)))
K_LAST = k
M.grounds += [(G_ALL, 901, 1002, 0.0)]
# teleport to the far end (during the crane whip f1003-1008): toes on 362.6 smoots... head top on the END line
kE = (END - LIE_L) / LIE_L          # far end: head top on the END line
def far_hips(): return V((LX, lie_hips(kE), 0.2))
M.key(1003, PS.sphinx(h(-22, -20, 0)), PR(90), far_hips())
for f, hh in ((1025, h(-10, -22, 0)), (1035, h(-30, -26, 5)), (1050, h(-26, -30, 0)), (1070, h(-20, -24, 0)), (1088, h(-24, -18, -4)),
              (1120, h(-18, -10, 0)), (1150, h(-34, -16, 0)), (1200, h(-28, -12, 3)), (1260, h(-24, -16, 0)), (1300, h(-20, -10, 0))):
    M.key(f, PS.sphinx(hh), PR(90), far_hips())
M.grounds += [(G_ALL, 1003, 1335, 0.0)]
# --- S11 stands up at the far end, dusts palms
M.key(1318, PS.sphinx(h(-18, -10, 0)), PR(90), far_hips())
M.key(1330, PS.pushup(h(-8, -8, 0)), TL(78, 90), far_hips() + V((0, -0.05, 0.4)))
M.key(1340, PS.allfours(h(-4, -6, 0)), PR(90), V((LX, lie_hips(kE) - 0.05, 0.5)))
M.key(1349, PS.squat(h(-4, -10, 0), lean=20), ST(90), V((LX, lie_hips(kE) - 0.25, 0.6)))
M.key(1360, PS.stand(h(-4, -16, 0)), ST(90), V((LX, lie_hips(kE) - 0.05, 0.95)))
dust = lambda w, d: {'R': (V((LX - 0.05, lie_hips(kE) - 0.05 + d, 0.92)), V((LX - 0.6, lie_hips(kE) - 0.5, 0.9)), None, w, 0.0),
                     'L': (V((LX + 0.05, lie_hips(kE) - 0.05 - d, 0.92)), V((LX + 0.6, lie_hips(kE) - 0.5, 0.9)), None, w, 0.0)}
M.key(1364, PS.stand(h(4, -18, 0)), ST(90), V((LX, lie_hips(kE) - 0.05, 0.95)), dust(0.0, 0.0))
M.key(1368, PS.stand(h(6, -18, 0)), ST(90), V((LX, lie_hips(kE) - 0.05, 0.95)), dust(0.8, 0.05))
M.key(1373, PS.stand(h(0, -20, 0)), ST(90), V((LX, lie_hips(kE) - 0.05, 0.95)), dust(0.0, 0.0))
M.grounds += [(G_ALL, 1336, 1350, 0.0), (G_STAND, 1351, 1530, 0.0)]
# --- S12 laugh (head back), laugh-tear wipe (no contact), warm smile at the mark; he faces the camera side (+X)
SY = lie_hips(kE) - 0.05
for f, pose in ((1390, PS.stand(h(-6, -40, 0))), (1410, PS.stand(h(-10, -60, 0), lean=-4)), (1420, PS.stand(h(-24, -50, 4), lean=-10)),
                (1430, PS.stand(h(-18, -44, -4), lean=-6)), (1452, PS.stand(h(4, -40, 0), lean=4)), (1470, PS.stand(h(14, -50, 0), lean=6)),
                (1500, PS.stand(h(10, -44, 2), lean=4)), (1522, PS.stand(h(8, -40, 0), lean=3))):
    M.key(f, pose, ST(90), V((LX, SY, 0.95)))
# --- S13: MAIN is not live (the cyan ghost carries him); S14-S16 leaning on the railing over the phone
RY = 605.0; RAIL = V((3.30, RY, 1.21))
lean_hips = V((2.78, RY, 0.95))
rail_hands = lambda wR=1.0: {'R': (V((3.18, RY - 0.30, 1.235)), V((2.9, RY - 0.7, 0.9)), hand_rot('R', (1, 0, -0.1), (0, 0, -1)), wR, wR),
                             'L': (V((3.18, RY + 0.30, 1.235)), V((2.9, RY + 0.7, 0.9)), hand_rot('L', (1, 0, -0.1), (0, 0, -1)), 1.0, 1.0)}
M.key(1530, PS.stand(h(10, 0, 0)), ST(90), V((2.78, RY - 1.75, 0.95)))
# director v2: no cyan ghost; in the TODAY shot MAIN walks up the bridge to his railing spot (seen ahead of the marks)
M.key(1649, PS.stand(h(4, 0, 0)), ST(90), V((2.78, RY - 1.75, 0.95)))
M.key(1655, PS.step('contact', 'L', h(4, 0, 0)), ST(90), V((2.78, RY - 1.62, 0.92)))
M.key(1663, PS.step('pass', 'L', h(4, 0, 0)), ST(90), V((2.78, RY - 1.36, 0.95)))
M.key(1671, PS.step('contact', 'R', h(4, 0, 0)), ST(90), V((2.78, RY - 1.10, 0.92)))
M.key(1679, PS.step('pass', 'R', h(4, 0, 0)), ST(90), V((2.78, RY - 0.92, 0.95)))
M.key(1687, PS.step('contact', 'L', h(4, 4, 0)), ST(90), V((2.78, RY - 0.66, 0.92)))
M.key(1695, PS.step('pass', 'L', h(4, 8, 0)), ST(90), V((2.78, RY - 0.40, 0.95)))
M.key(1701, PS.stand(h(10, 10, 0)), ST(60), V((2.78, RY - 0.12, 0.95)))
M.grounds += [(G_STAND, 1640, 1704, 0.0)]
M.locks += [('ballL', 1655, 1669, 1.0), ('ballR', 1671, 1685, 1.0), ('ballL', 1687, 1699, 1.0)]
for f, hh, wR, ln in ((1705, h(30, 0, 0), 1.0, 18), (1760, h(36, 4, 0), 1.0, 18), (1790, h(28, 0, 4), 1.0, 18), (1806, h(-14, -10, 0), 1.0, 10),
                      (1825, h(-18, -14, -3), 1.0, 9), (1840, h(-6, -8, 0), 1.0, 10), (1858, h(30, 0, 0), 1.0, 18)):
    M.key(f, PS.stand(hh, lean=ln), ST(0), lean_hips, rail_hands(wR))   # S14: he looks up from the phone at the camera on "famous" 
PHONE_TAP = V((3.30, RY + 0.035, 1.232))
tap = lambda z, w: {'R': (PHONE_TAP + V((-0.075, -0.05, z + 0.06)), V((2.9, RY - 0.7, 1.0)), hand_rot('R', (0.85, 0.35, -0.4), (0.3, 0, -1)), w, w),
                    'L': rail_hands()['L']}
M.key(1862, PS.stand(h(34, 0, 0), lean=18), ST(0), lean_hips, tap(0.06, 1.0))
M.key(1870, PS.stand(h(36, 0, 0), lean=18), ST(0), lean_hips, tap(0.0, 1.0))
M.key(1880, PS.stand(h(36, 0, 0), lean=18), ST(0), lean_hips, tap(0.05, 1.0))
M.key(1900, PS.stand(h(38, 4, 0), lean=18), ST(0), lean_hips, tap(0.05, 1.0))
M.key(1906, PS.stand(h(38, 4, 0), lean=18), ST(0), lean_hips, tap(0.0, 1.0))
M.key(1916, PS.stand(h(32, 0, 0), lean=18), ST(0), lean_hips, tap(0.06, 1.0))
M.key(1960, PS.stand(h(-10, -16, -4), lean=10), ST(0), lean_hips, tap(0.10, 1.0))
M.key(1975, PS.stand(h(-4, -8, 0), lean=10), ST(0), lean_hips, tap(0.09, 1.0))
M.key(1990, PS.stand(h(-10, -16, 0), lean=9), ST(0), lean_hips, rail_hands())
M.key(2005, PS.stand(h(-10, -28, 3), lean=10), ST(0), lean_hips, rail_hands())
M.key(2026, PS.stand(h(-10, -28, 3), lean=10), ST(0), lean_hips, rail_hands())   # holds at the railing through the screen insert
# --- S16 (director audit v206): MAIN stands on a giant 3D city map, phone in his right hand; the journey is laid out in lying
# Smoots along the route ahead of him (+Y). Teleport at the cut f2026/2027 and back at f2199/2200 (CONSTANT holds).
J0 = V((-20000.0, 0.0, 0.0)); JH = J0 + V((0, 0, 0.95))
def ph_hold(w=1.0):
    return {'R': (JH + V((0.12, 0.30, 0.28)), JH + V((0.55, -0.25, -0.05)), hand_rot('R', (-0.55, 0.55, 0.25), (-0.15, -0.55, 0.82)), w, w)}
def ph_point(w):
    d = ph_hold(); d['L'] = (JH + V((-0.22, 0.62, 0.50)), JH + V((-0.65, 0.05, 0.10)), None, w, 0.0); return d
M.key(2027, PS.stand(h(34, 0, 0)), ST(90), JH, ph_hold())
M.key(2060, PS.stand(h(30, 6, 0)), ST(90), JH, ph_hold())
M.key(2092, PS.stand(h(26, 0, 0)), ST(90), JH, ph_hold())
M.key(2106, PS.stand(h(-2, -6, 0)), ST(90), JH, ph_point(0.0))
M.key(2122, PS.stand(h(-6, -4, 0), lean=-3), ST(90), JH, ph_point(1.0))
M.key(2170, PS.stand(h(-8, 4, 0), lean=-3), ST(90), JH, ph_point(1.0))
M.key(2199, PS.stand(h(-8, 6, 0), lean=-3), ST(90), JH, ph_point(1.0))
for f, hh in ((2200, h(-4, -28, 0)), (2215, h(-8, -24, 3)), (2240, h(-30, -10, 0)), (2255, h(-34, -6, 0))):
    M.key(f, PS.stand(hh, lean=10), ST(0), lean_hips, rail_hands())
M.grounds += [(G_STAND, 1531, 2255, 0.0)]
# --- S17-S19 at the stack base on the far-bank road (z = -1.45), facing +X (the camera side)
ZB = -1.48; BASE = V((8.0, 697.6, ZB))   # far-bank promenade, clear of the bridge deck
STIFF = PS.merge(PS.LEGS_STAND, {'LeftArm': (0, 0, 2), 'RightArm': (0, 0, -2), 'LeftForeArm': (0, -2, 0), 'RightForeArm': (0, -2, 0)})
def stiff(hh): d = dict(STIFF); d.update(PS.merge({'Neck': (hh[2] * 0.4, hh[0] * 0.4, hh[1] * 0.4), 'Head': (hh[2] * 0.6, hh[0] * 0.6, hh[1] * 0.6)})); return d
SB = BASE + V((0, 0, 0.95)); SIDE = BASE + V((0, -0.75, 0.95))
M.key(2256, PS.stand(h(-30, 0, 0)), ST(0), SB)
M.key(2290, stiff(h(0, 0, 0)), ST(0), SB); M.key(2300, stiff(h(0, -14, 0)), ST(0), SB); M.key(2330, stiff(h(0, 0, 0)), ST(0), SB)
M.key(2345, PS.step('contact', 'R', h(0, 10, 0)), ST(-90), BASE + V((0, -0.4, 0.92)))
M.key(2360, PS.stand(h(-10, 40, 0)), ST(0), SIDE)
M.key(2372, PS.stand(h(-40, 30, 0)), ST(0), SIDE)
M.key(2400, PS.stand(h(-50, 24, 0)), ST(0), SIDE)
M.key(2564, PS.stand(h(-50, 20, 0)), ST(0), SIDE)
# --- ending (director audit v206): no crouch; he stands tall and proud, hands on hips, chin up at the stack, then at the camera
def hips_hands(hp):
    return {'R': (hp + V((0.06, -0.21, 0.02)), hp + V((-0.35, -0.65, 0.15)), hand_rot('R', (0.25, 0.15, -1), (0, 1, 0)), 1.0, 1.0),
            'L': (hp + V((0.06, 0.21, 0.02)), hp + V((-0.35, 0.65, 0.15)), None, 1.0, 0.0)}
M.key(2700, PS.stand(h(-46, 10, 0)), ST(0), SIDE)
M.key(2716, PS.stand(h(-40, 6, 0), lean=-4), ST(0), SIDE, hips_hands(SIDE))
M.key(2750, PS.stand(h(-30, 4, 0), lean=-7), ST(0), SIDE, hips_hands(SIDE))
M.key(2785, PS.stand(h(-10, 0, 0), lean=-7), ST(0), SIDE, hips_hands(SIDE))
M.key(2820, PS.stand(h(-6, -4, 0), lean=-7), ST(0), SIDE, hips_hands(SIDE))
M.grounds += [(G_STAND, 2256, 2820, ZB)]
M.locks += [('ballL', 2256, 2340, 1.0), ('ballR', 2256, 2340, 1.0), ('ballL', 2362, 2820, 1.0), ('ballR', 2362, 2820, 1.0)]
WM = M.bake(1, FEND, report={1: ['palmR', 'head'], 518: ['toeR', 'head', 'elbowR'], 786: ['heelR', 'heelL'], 1870: ['palmR', 'head']})
BD.linear_all(M.rig)
# fingers: relaxed / flat on the pavement / pointing / thumbs
for f, s, p in ((1, 'R', 'flat'), (1, 'L', 'relaxed'), (30, 'R', 'relaxed'), (262, 'L', 'relaxed'), (270, 'L', 'flat'), (300, 'L', 'flat'), (306, 'L', 'relaxed'),
                (330, 'R', 'relaxed'), (346, 'R', 'point'), (408, 'R', 'point'), (414, 'R', 'relaxed'),
                (480, 'R', 'flat'), (480, 'L', 'flat'), (742, 'R', 'relaxed'), (742, 'L', 'relaxed'), (830, 'R', 'flat'), (830, 'L', 'flat'),
                (1360, 'R', 'relaxed'), (1360, 'L', 'relaxed'), (1530, 'R', 'flat'), (1530, 'L', 'flat'), (1860, 'R', 'point'), (1985, 'R', 'point'),
                (1990, 'R', 'flat'), (2027, 'R', 'relaxed'), (2027, 'L', 'relaxed'), (2110, 'L', 'point'), (2200, 'R', 'flat'), (2200, 'L', 'relaxed'), (2256, 'R', 'relaxed'), (2256, 'L', 'relaxed'), (2712, 'R', 'fist'), (2712, 'L', 'fist')):
    HF.grip(M.rig, f, s, p)
HF.face_beats(MB, [
    (1, 'grin', 3), (20, 'grin_big', 6), (44, 'smirk', 8), (72, 'grin', 6), (100, 'smirk', 8), (140, 'whistle', 8), (165, 'squint_up', 8),
    (205, 'focus', 8), (257, 'aha', 4), (265, 'laugh', 6), (276, 'no', 6), (305, 'smirk', 6),
    (330, 'aha', 6), (360, 'grin_big', 8), (392, 'grin', 6), (405, 'smirk', 6), (420, 'determined', 6),
    (445, 'proud', 6), (465, 'puff', 6), (500, 'effort', 8), (520, 'grin_big', 6), (560, 'grin', 8), (600, 'smirk', 8), (648, 'halfsmile', 6),
    (662, 'aha', 6), (675, 'grin', 6), (695, 'effort', 6), (720, 'grin', 6), (760, 'determined', 8), (782, 'proud', 6),
    (828, 'weary', 6), (850, 'grin_big', 6), (880, 'grin', 8), (910, 'determined', 6), (948, 'effort', 4), (955, 'wow', 3),
    (962, 'grin', 4), (1000, 'effort', 6), (1025, 'wipe_tired', 6), (1035, 'proud', 8), (1050, 'grin_big', 6), (1070, 'puff', 6), (1088, 'sheepish', 6),
    (1120, 'halfsmile', 8), (1150, 'proud', 8), (1200, 'grin', 8), (1300, 'determined', 6), (1330, 'effort', 6), (1362, 'proud', 6),
    (1400, 'grin_big', 6), (1415, 'laugh', 5), (1440, 'laugh', 6), (1460, 'grin', 6), (1470, 'grin_big', 8), (1500, 'grin', 8),
    (1705, 'focus', 6), (1760, 'concentrate', 8), (1790, 'aha', 6), (1805, 'wow', 4), (1825, 'grin_big', 6), (1840, 'grin', 6),
    (1865, 'focus', 6), (1906, 'aha', 4), (1930, 'halfsmile', 6), (1956, 'aha', 4), (1960, 'laugh', 6), (1985, 'grin_big', 6), (2005, 'proud', 6),
    (2030, 'focus', 6), (2075, 'aha', 6), (2108, 'grin_big', 6), (2150, 'proud', 8), (2200, 'grin', 6), (2225, 'smirk', 6), (2240, 'aha', 6),
    (2256, 'awe', 8), (2290, 'determined', 6), (2300, 'smirk', 6), (2330, 'grin', 6), (2370, 'wow', 6), (2420, 'awe', 8),
    (2700, 'awe', 6), (2720, 'proud', 8), (2760, 'grin_big', 8), (2795, 'proud', 8)], FEND)
HF.blinks(MB, [40, 115, 182, 232, 300, 392, 470, 540, 610, 735, 800, 875, 960, 1095, 1170, 1250, 1345, 1452, 1600, 1730, 1825, 1886,
               1995, 2100, 2225, 2320, 2470, 2620, 2775])

# ======================= YOUNG A (chalk, tape, brush) and B (cheers, points) =======================
def yk(actor, f, pose, orient, hips, ik=None): actor.key(f, pose, orient, hips, ik)
# A: S01 squatting behind-left of MAIN (facing +Y), chalk in the right fist; points with the left hand
AH = V((LX - 0.75, -1.55, 0.6))
pointL = lambda tgt, w, base: {'L': (base + V(tgt), base + V((0.3, -0.6, 0)), None, w, 0.0)}
yk(YA, 1, PS.squat(h(10, -10, 0), lean=15), ST(90), AH)
yk(YA, 60, PS.squat(h(-6, 0, 0), lean=15), ST(90), AH, {'L': (V((LX - 0.6, -1.0, 1.15)), V((LX - 0.2, -1.6, 0.8)), None, 0.0, 0.0)})
yk(YA, 70, PS.squat(h(-10, 0, 0), lean=15), ST(90), AH, {'L': (V((LX - 0.62, -0.95, 1.2)), V((LX - 0.2, -1.6, 0.8)), None, 1.0, 0.0)})
yk(YA, 110, PS.squat(h(-8, 4, 0), lean=15), ST(90), AH, {'L': (V((LX - 0.62, -0.95, 1.2)), V((LX - 0.2, -1.6, 0.8)), None, 0.0, 0.0)})
# S03 A kneels at MAIN's right (x+), tape case in the right fist in front of the chest; blade out, buckles, toss over the shoulder
AT = V((LX + 0.85, -0.55, 0.6))
tape_hold = lambda dz, w: {'R': (AT + V((-0.08, 0.45, 0.32 + dz)), AT + V((0.4, 0.1, 0.0)), hand_rot('R', (0, 0.3, -1), (1, 0, 0)), w, w)}
yk(YA, 130, PS.squat(h(10, 0, 0), lean=15), ST(90), AT, tape_hold(0, 1.0))
yk(YA, 200, PS.squat(h(20, 0, 0), lean=15), ST(90), AT, tape_hold(0, 1.0))
yk(YA, 255, PS.squat(h(24, 0, 0), lean=15), ST(90), AT, tape_hold(0.02, 1.0))
yk(YA, 268, PS.squat(h(0, 30, 0), lean=15), ST(90), AT, tape_hold(0.08, 1.0))
yk(YA, 281, PS.squat(h(-6, 30, 0), lean=15), ST(90), AT, {'R': (AT + V((0.42, 0.12, 0.85)), AT + V((0.9, -0.1, 0.3)), None, 1.0, 0.0)})
yk(YA, 292, PS.squat(h(-10, 30, 0), lean=15), ST(90), AT, {'R': (AT + V((0.3, -0.08, 1.25)), AT + V((0.9, -0.1, 0.3)), None, 1.0, 0.0)})
yk(YA, 300, PS.squat(h(-14, 24, 0), lean=15), ST(90), AT, {'R': (AT + V((0.32, -0.25, 1.1)), AT + V((0.9, -0.1, 0.3)), None, 1.0, 0.0)})
yk(YA, 316, PS.squat(h(0, 10, 0), lean=15), ST(90), AT, {'R': (AT + V((0.32, -0.25, 1.1)), AT + V((0.9, -0.1, 0.3)), None, 0.0, 0.0)})
# S04 A points at MAIN with the right hand (index), B with the left
yk(YA, 326, PS.squat(h(0, 30, 0), lean=15), ST(90), AT, {'L': (AT + V((-0.42, 0.3, 0.75)), AT + V((-0.6, -0.3, 0.3)), None, 0.0, 0.0)})
yk(YA, 334, PS.squat(h(0, 34, 0), lean=15), ST(90), AT, {'L': (AT + V((-0.5, 0.3, 0.8)), AT + V((-0.6, -0.3, 0.3)), None, 1.0, 0.0)})
yk(YA, 380, PS.squat(h(4, 30, 0), lean=15), ST(90), AT, {'L': (AT + V((-0.5, 0.3, 0.8)), AT + V((-0.6, -0.3, 0.3)), None, 1.0, 0.0)})
yk(YA, 392, PS.squat(h(4, 20, 0), lean=15), ST(90), AT, {'L': (AT + V((-0.5, 0.3, 0.8)), AT + V((-0.6, -0.3, 0.3)), None, 0.0, 0.0)})
YA.grounds += [(G_STAND, 1, 440, 0.0)]
# S06 + S08: A on all fours facing -X at MAIN's head end, chalk line under the right hand (x 1.25 -> 1.75)
def a_knee(hips, w=1.0):   # free left hand resting on his own left knee (keeps it out of MAIN's face close-ups)
    return {'L': (hips + V((-0.30, -0.34, 0.08)), hips + V((-0.05, -0.75, 0.45)), None, w, 0.0)}
def a_chalk(f0, k, frames):
    ly = chalk_line_y(k); hips = V((2.28 + 0.1 * k, ly - float(__import__('os').environ.get('CHOFF', '0.44')), 0.5))   # squat beside the line (NATURAL POSTURE RULE)
    yk(YA, f0 - 30, PS.squat(h(10, 0, 0), lean=62, spread=28), ST(180), hips, {'R': (tool_wrist((2.08, ly, 0.07), TIP_CHALK), V((2.4, ly + 0.6, 0.6)), draw_rot(), 1.0, 1.0), **a_knee(hips)})
    for j, ff in enumerate(frames):
        x = 2.04 - 0.32 * j / (len(frames) - 1)
        yk(YA, ff, PS.squat(h(16, 0, 0), lean=62, spread=28), ST(180), hips, {'R': (tool_wrist((x, ly, 0.004), TIP_CHALK), V((2.4, ly + 0.6, 0.6)), draw_rot(), 1.0, 1.0), **a_knee(hips)})
    yk(YA, frames[-1] + 10, PS.squat(h(4, -20, 0), lean=62, spread=28), ST(180), hips, {'R': (tool_wrist((1.78, ly, 0.08), TIP_CHALK), V((2.4, ly + 0.6, 0.6)), draw_rot(), 1.0, 1.0), **a_knee(hips)})
    return hips
yk(YA, 420, PS.stand(h(0, 0, 0)), ST(90), V((2.6, 0.4, 0.95)))
A6 = a_chalk(582, 0, (582, 592, 602, 612, 625))
yk(YA, 655, PS.stand(h(14, -30, 0)), ST(180), V((A6.x + 0.35, A6.y, 0.95)))   # mark done: he stands and steps back out of MAIN's face close-up
yk(YA, 700, PS.stand(h(10, -20, 0)), ST(180), V((A6.x + 0.35, A6.y, 0.95)))
# A rises and steps back behind the low S07 feet camera (x ~2.25), then drops beside line 1 during the whip
yk(YA, 752, PS.stand(h(0, 10, 0)), ST(180), V((A6.x + 0.6, A6.y, 0.95)))
yk(YA, 812, PS.stand(h(0, 0, 0)), ST(180), V((A6.x + 0.6, chalk_line_y(1) - 0.44, 0.95)))   # walks behind the camera (off frame)
A8 = a_chalk(860, 1, (860, 868, 876, 884, 890))
YA.grounds += [(G_STAND, 441, 950, 0.0)]
# S10-S11 at the far end: A paints "SMOOTS" (baseline +X, read from the -Y side: x 1.02 -> 1.80 at y = END + 1.2)
# on all fours facing -Y beyond the word; the can stands at its right end
WYP = END + 1.2; CANP = V((2.02, END + 1.55, 0.0))   # beside A's right foot (clear of his knees)
def draw_rot_y():    # facing -Y: tool tip (bone X) points down
    return hand_rot('R', (0, -1, -0.35), (1, 0, 0))
def a_hips_for(x): return V((x + 0.34, WYP + 0.42, 0.5))   # squatting beyond the word
yk(YA, 1064, PS.squat(h(10, 0, 0), lean=15), ST(-90), V((2.45, END + 2.3, 0.6)))
yk(YA, 1098, PS.squat(h(10, 0, 0), lean=62, spread=28), ST(-90), a_hips_for(2.3), {'R': (tool_wrist(CANP + V((0, 0, 0.30)), TIP_BRUSH, draw_rot_y()), V((2.6, WYP + 0.4, 0.6)), draw_rot_y(), 1.0, 1.0)})
yk(YA, 1110, PS.squat(h(16, 0, 0), lean=62, spread=28), ST(-90), a_hips_for(2.3), {'R': (tool_wrist(CANP + V((0, 0, 0.16)), TIP_BRUSH, draw_rot_y()), V((2.6, WYP + 0.4, 0.6)), draw_rot_y(), 1.0, 1.0)})
yk(YA, 1124, PS.squat(h(14, 0, 0), lean=62, spread=28), ST(-90), a_hips_for(1.2), {'R': (tool_wrist((1.02, WYP, 0.06), TIP_BRUSH, draw_rot_y()), V((1.5, WYP + 0.4, 0.6)), draw_rot_y(), 1.0, 1.0)})
for j in range(9):
    ff = 1136 + 94 * j // 8; x = 1.02 + 0.78 * j / 8
    yk(YA, ff, PS.squat(h(18, 0, 0), lean=62, spread=28), ST(-90), a_hips_for(x), {'R': (tool_wrist((x, WYP + 0.06 * ((j % 2) - 0.5), 0.004), TIP_BRUSH, draw_rot_y()), V((x + 0.4, WYP + 0.4, 0.6)), draw_rot_y(), 1.0, 1.0)})
yk(YA, 1240, PS.squat(h(0, 10, 0), lean=62, spread=28), ST(-90), a_hips_for(1.9), {'R': (tool_wrist((1.95, WYP + 0.1, 0.15), TIP_BRUSH, draw_rot_y()), V((2.3, WYP + 0.4, 0.6)), draw_rot_y(), 1.0, 1.0)})
yk(YA, 1256, PS.squat(h(0, 0, 0), lean=15), ST(-90), V((2.0, WYP + 0.85, 0.6)))
yk(YA, 1300, PS.stand(h(0, 0, 0)), ST(-90), V((0.55, END + 1.9, 0.95)))
yk(YA, 1372, PS.stand(h(0, 0, 0)), ST(-90), V((0.55, END + 1.9, 0.95)))
yk(YA, 1374, PS.stand(h(0, -40, 0)), ST(-60), V((2.4, SY + 0.9, 0.95)))
# S12 A + B double over laughing beside MAIN
LA = V((2.4, SY + 0.9, 0.95)); LB = V((2.5, SY - 0.9, 0.95))
for f, lean, hp in ((1380, 0, 0), (1418, 30, 20), (1430, 18, -10), (1445, 34, 24), (1470, 10, -6), (1522, 6, 0)):
    yk(YA, f, PS.stand(h(hp, -40, 0), lean=lean), ST(-60), LA)
YA.grounds += [(G_STAND, 951, 1530, 0.0)]
# S13 A repaints the marks year by year (all fours facing -X, brush on the 350 mark)
M350 = 350 * SMOOT
def a_repaint(f0, dy):     # A on all fours facing -Y (toward the camera side), brush on the 350 mark under his right hand
    for j, (ff, x) in enumerate(((f0, 0.80), (f0 + 6, 0.62), (f0 + 12, 0.80), (f0 + 18, 0.62))):
        yk(YA, ff, PS.squat(h(18, 0, 0), lean=62, spread=28), ST(-90), V((x + 0.34, M350 + 0.35 + 0.42 + dy, 0.5)), {'R': (tool_wrist((x, M350 + 0.35 + dy, 0.004), TIP_BRUSH, draw_rot_y()), V((x + 0.5, M350 + 0.8, 0.6)), draw_rot_y(), 1.0, 1.0)})
for i, f0 in enumerate((1545, 1582, 1618, 1652)): a_repaint(f0, 0.0)
yk(YA, 1523, PS.squat(h(10, 0, 0), lean=62, spread=28), ST(-90), V((1.14, M350 + 0.77, 0.5)), {'R': (tool_wrist((0.8, M350 + 0.35, 0.12), TIP_BRUSH, draw_rot_y()), V((1.3, M350 + 0.8, 0.6)), draw_rot_y(), 1.0, 1.0)})
yk(YA, 1536, PS.squat(h(14, 0, 0), lean=62, spread=28), ST(-90), V((1.14, M350 + 0.77, 0.5)), {'R': (tool_wrist((0.8, M350 + 0.35, 0.10), TIP_BRUSH, draw_rot_y()), V((1.3, M350 + 0.8, 0.6)), draw_rot_y(), 1.0, 1.0)})
YA.grounds += [(G_STAND, 1531, 1710, 0.0)]
yk(YA, 1720, PS.stand(), ST(90), V((2.6, -30, 0.95)))
WA = YA.bake(1, 1730)
BD.linear_all(YA.rig)
for f, s, p in ((1, 'R', 'fist'), (1, 'L', 'relaxed'), (64, 'L', 'point'), (112, 'L', 'relaxed'), (125, 'R', 'fist'), (296, 'R', 'flat'),
                (318, 'R', 'fist'), (326, 'L', 'point'), (395, 'L', 'relaxed'), (540, 'R', 'fist'), (540, 'L', 'flat'), (700, 'R', 'fist'),
                (1064, 'R', 'fist'), (1300, 'R', 'fist'), (1380, 'R', 'relaxed'), (1380, 'L', 'relaxed'), (1530, 'R', 'fist'), (1530, 'L', 'flat')):
    HF.grip(YA.rig, f, s, p)
vis(YA.meshes, [(1, 111), (194, 316), (317, 440), (559, 910), (1064, 1522), (1523, 1704)])
# B: S01 standing behind, bounces and fist-pumps; S04 points; S06 leans in pointing at the line; S12 laughing
BH = V((LX + 0.9, -2.25, 0.95))
for f, lean, hp, wz in ((1, 0, 0, 0.0), (20, 6, 6, 0.0), (34, 0, -6, 1.0), (44, 0, -8, 1.0), (56, 6, 0, 0.0), (90, 4, 4, 0.0), (121, 0, 0, 0.0)):
    yk(YB, f, PS.stand(h(hp, 0, 0), lean=lean), ST(90), BH - V((0, 0, 0.04 if f in (20, 56) else 0)),
       {'L': (BH + V((-0.27, 0.12, 0.95)), BH + V((-0.85, -0.2, 0.5)), None, wz, 0.0)})   # fist pump above his left shoulder (B faces +Y)
for f, w in ((326, 0.0), (334, 1.0), (382, 1.0), (392, 0.0)):
    yk(YB, f, PS.stand(h(14, -10, 0), lean=8), ST(90), V((LX - 0.3, -1.6, 0.95)), {'L': (V((LX - 0.15, -0.95, 1.2)), V((LX - 0.8, -1.4, 1.0)), None, w, 0.0)})
B6 = V((2.75, 0.55, 0.95))
for f, w in ((560, 0.0), (590, 1.0), (640, 1.0), (660, 0.0)):
    yk(YB, f, PS.stand(h(30, 30, 0), lean=26), ST(150), B6, {'L': (B6 + V((-0.45, 0.5, 0.25)), B6 + V((0.2, 0.8, 0.0)), None, w, 0.0)})
for f, lean, hp in ((1380, 0, 0), (1416, 34, 24), (1428, 20, -8), (1446, 30, 20), (1472, 8, -6), (1522, 6, 0)):
    yk(YB, f, PS.stand(h(hp, 30, 0), lean=lean), ST(100), LB)
YB.grounds += [(G_STAND, 1, 1530, 0.0)]
WBk = YB.bake(1, 1530)
BD.linear_all(YB.rig)
for f, s, p in ((1, 'L', 'relaxed'), (1, 'R', 'relaxed'), (30, 'L', 'fist'), (60, 'L', 'relaxed'), (330, 'L', 'point'), (392, 'L', 'relaxed'),
                (586, 'L', 'point'), (662, 'L', 'relaxed')):
    HF.grip(YB.rig, f, s, p)
vis(YB.meshes, [(1, 121), (317, 437), (559, 686), (1374, 1522)])

# teleports (a character re-placed between set-ups): CONSTANT on the frame before the jump, so START-shutter motion blur never
# smears the body across the gap (f2255: MAIN railing -> stack base rendered as an empty frame once the whip there became a cut)
def hold_teleports(rig, thr=0.3):
    fcs = list(iter_fcurves(rig.animation_data.action))
    hip = [fc for fc in fcs if fc.data_path.endswith('"].location') and 'Hips' in fc.data_path]
    jumps = set()
    for fc in hip:
        kp = fc.keyframe_points
        d = [abs(kp[i + 1].co.y - kp[i].co.y) for i in range(len(kp) - 1)]
        for i in range(1, len(d) - 1):   # an isolated jump (quiet frames on both sides), not a fast move or a hidden glide
            if d[i] > thr and d[i - 1] < thr / 4 and d[i + 1] < thr / 4: jumps.add(int(round(kp[i].co.x)))
    for fc in fcs:
        for k_ in fc.keyframe_points:
            if int(round(k_.co.x)) in jumps: k_.interpolation = 'CONSTANT'
    print('TELEPORT_HOLDS', rig.name, sorted(jumps), flush=True)
for rg_ in (M.rig, YA.rig, YB.rig): hold_teleports(rg_)

exec(open(os.path.join(HERE, 'film_props.py')).read())
