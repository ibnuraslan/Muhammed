"""WTF-004 v201 stage 2: performance, eye macro, devices, camera, grade.  blender -b base.blend --python anim.py -- VO.mp3 OUT.blend
Director plan: blender/director/plans/WTF-004_PLAN.md (simplified where noted in STATUS.md). VO-timed from frame 1 (60 fps)."""
import bpy, sys, os, math, random
from mathutils import Vector as V, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import cast
from cast import Character, P, child_of
cast.EXPR['calm_closed'] = {'vis_M': 0.9, 'brows_up': 0.3}
cast.EXPR['halfsmile_closed'] = {'vis_O': 0.3, 'brows_up': 0.4}
A = sys.argv[sys.argv.index('--') + 1:]
VO, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
ONLY = os.environ.get('ONLY')          # debug: build only
FEND = 2010
sc = bpy.context.scene; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
R0 = V(sc['R0']); E = V((0, 0, 1.5))
def T(s): return 1 + round(s * 60)

def vis(o, ranges):
    key_hide(o, 1, True)
    for a, b in ranges: key_hide(o, a, False); key_hide(o, b + 1, True)
    for ch_ in [OB[c.name] for c in o.children_recursive]:
        key_hide(ch_, 1, True)
        for a, b in ranges: key_hide(ch_, a, False); key_hide(ch_, b + 1, True)

# ---------------------------------------------------------------- shots (film frames)
SH = {1: (1, 88), 2: (89, 144), 3: (145, 273), 4: (274, 363), 5: (364, 474), 6: (475, 574), 65: (575, 594), 7: (595, 726), 8: (727, 864),
      9: (865, 957), 95: (958, 1017), 10: (1018, 1149), 11: (1150, 1239), 111: (1240, 1353), 12: (1354, 1443), 122: (1444, 1500), 123: (1501, 1530),
      121: (1531, 1620), 13: (1621, 1690), 131: (1691, 1760), 14: (1761, 1850), 141: (1851, 1899), 15: (1900, FEND)}
SET_OF = {1: 'RIVER', 2: 'RIVER', 3: 'RIVER', 4: 'RIVER', 5: 'RIVER', 6: 'BED', 65: 'BED', 7: 'BED', 8: 'EXAM', 9: 'EXAM', 95: 'EXAM',
          10: 'EXAM', 11: 'EXAM', 111: 'EXAM', 12: 'EXAM', 122: 'EXAM', 123: 'EXAM', 121: 'EXAM', 13: 'EXAM', 131: 'EXAM', 14: 'EXAM', 141: 'EXAM', 15: 'EXAM'}

# ---------------------------------------------------------------- characters (reuse the IK set-up saved in the C25 file)
class Ch(Character):
    def add_ik(self):
        T_ = {}
        for s, S in (('R', 'Right'), ('L', 'Left')):
            tgt = OB[self.p + '_IK_' + s]; pole = OB[self.p + '_Pole_' + s]
            ik = self.rig.pose.bones[P + S + 'ForeArm'].constraints['IK']; cr = self.rig.pose.bones[P + S + 'Hand'].constraints['HandRot']
            T_[s] = (tgt, pole, ik, cr)
        return T_
def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
M_RIG = OB['Main_Rig']; W_RIG = OB['Woman_Rig']
reset_pose(M_RIG); reset_pose(W_RIG)
M = Ch('Main', M_RIG, OB['Main_Body'], OB['MAIN_ROOT'], bpy.data.collections['MAIN'])
W = Ch('Woman', W_RIG, OB['Woman_Body'], OB['WOMAN_ROOT'], bpy.data.collections['WOMAN'])
# costumes: MAIN mustard tee throughout; WOMAN = the doctor: white top (coat colour), her own jeans
def shirt_swap(mat, hexc, use_orig=0.0):
    for n in bpy.data.materials[mat].node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = use_orig; n.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1)
shirt_swap('Main_Shirt', '#C9961E')
shirt_swap('Woman_Shirt', '#EEF2F4')

# ---------------------------------------------------------------- stances
M_RIV = (R0.x, R0.y, 0, 90)                         # riverbank, facing the water (+Y)
M_BED = (79.93, 0.42, 0.665, -90, -84)              # lying on his back, head on the pillow (+Y)
M_STOOL = (19.45, 0.75, 0, 0)                       # exam stool (C25 measured seat), facing the chart (+X)
W_DOC0 = (18.75, 1.95, 0, -40)                      # by the desk (background, S8)
W_EXAM = (19.98, 1.22, 0, -135)                     # beside his left shoulder, facing his face (S10)
M.stance(1, *M_RIV); M.stance(475, *M_BED); M.stance(575, *M_BED); M.stance(727, *M_STOOL); M.stance(1150, *M_STOOL)
M.legs(1, 'stand'); M.legs(474, 'stand'); M.legs(475, 'lie'); M.legs(726, 'lie'); M.legs(727, 'sit_stool'); M.legs(FEND, 'sit_stool')
W.stance(1, 18.75, 1.95, 0, -40); W.stance(1018, *W_EXAM)
W.legs(1, 'stand'); W.legs(FEND, 'stand')
# blanket: legs to the waist only, raised so the legs stay under it; hide the bedroom asset laptop
for o in OB:
    if o.name == 'defaultMaterial.007':
        o.matrix_world = Matrix.Translation((0, -0.62, 0.10)) @ o.matrix_world

# ---------------------------------------------------------------- props bound to hands
ROD = OB['Rod']; BOT = OB['Bottle']; PEN = OB['Penlight']; STREAM = OB['PourStream']
def palm_frame(ch, side, f):
    sc.frame_set(f); bpy.context.view_layer.update()
    pb = ch.rig.pose.bones[P + ('Right' if side == 'R' else 'Left') + 'Hand']; Mh = ch.rig.matrix_world @ pb.matrix
    R3 = Mh.to_3x3().normalized(); sg = -1 if side == 'R' else 1
    c = Mh.translation + R3.col[1] * 0.075 + R3.col[2] * (0.03 * sg)
    return c, R3
def bind(o, ch, side, f, axis_sign=1.0, extra_rot=None):
    """place o in the fist at frame f (its local +Z along the hand's lateral axis) and Child Of the hand bone."""
    c, R3 = palm_frame(ch, side, f)
    z = (R3.col[0] * axis_sign).normalized(); y = R3.col[1].normalized(); x = y.cross(z).normalized(); y = z.cross(x)
    Mrot = Matrix((x, y, z)).transposed().to_4x4()
    if extra_rot: Mrot = Mrot @ extra_rot
    o.matrix_world = Matrix.Translation(c) @ Mrot
    bpy.context.view_layer.update()
    return child_of(o, ch.rig, P + ('Right' if side == 'R' else 'Left') + 'Hand', f)

# ================================================================ S1-S3, S5: riverbank
# right fist on the rod (lateral axis of the hand = rod axis); cast: rod back-up -> forward; hit at "struck" (f42)
def rodhand(f, lc, fing, palm): M.hand_local('R', f, lc, fing, palm, 1.0, 'low'); M.grip(f, 'R', 'fist')
rodhand(1, (0.46, -0.19, 1.10), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))        # rod out over the water, gentle twitches
rodhand(16, (0.47, -0.19, 1.13), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))
rodhand(30, (0.48, -0.18, 1.12), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))       # forward cast
rodhand(52, (0.44, -0.20, 1.04), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))
rodhand(88, (0.42, -0.20, 1.02), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))
rodhand(144, (0.42, -0.21, 1.03), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))
M.rest('L', 1); M.grip(1, 'L', 'relaxed')
# pain: left palm cups over (not on) the left eye after the hit, then drops
M.rest('L', 40)
for f, lc in ((48, (0.26, 0.15, 1.60)), (66, (0.27, 0.16, 1.605))):
    M.hand_local('L', f, lc, (-0.15, -0.45, 0.9), (-1.0, 0.1, 0.0), 1.0, 'out'); M.grip(f, 'L', 'cup')
for f, lc in ((80, (0.24, 0.20, 1.40)), (100, (0.22, 0.21, 1.30))):
    M.hand_local('L', f, lc, (0.2, -0.3, 0.9), (-0.8, -0.2, 0.0), 1.0, 'out'); M.grip(f, 'L', 'relaxed')
M.rest('L', 118); M.grip(140, 'L', 'relaxed')
M.body(1, 2, -4, 6); M.body(20, 4, -6, 10); M.body(36, 3, 2, 4); M.body(42, -4, -8, 26, 8)   # flinch away from the branch on "struck"
M.body(50, -3, 6, 22, 6); M.body(88, 1, 4, 16, 4); M.body(110, 2, 2, 8, 2); M.body(144, 2, 0, 4, 0)
for f, e, r in ((1, 'concentrate', 6), (24, 'focus', 6), (41, 'surprise', 3), (46, 'hurt', 4), (70, 'concern_peak', 8), (110, 'hurt', 8)):
    M.fb(f, e, r)
M.BLINKS = [12, 150, 330, 450, 560, 700, 760, 840, 990, 1080, 1140]
M.lid_hold = {1: (0.0, 0.0), 41: (0.95, 0.15), 60: (0.85, 0.1), 140: (0.55, 0.05), 263: (0.45, 0.0), 364: (0.12, 0.0), 475: (0.0, 0.0),
              475: (1.0, 1.0), 575: (1.0, 1.0), 595: (1.0, 1.0), 640: (0.0, 0.0), 727: (0.35, 0.0), 1018: (0.0, 0.0)}
# S3 (145-262) rod set down in a forked stick (hard cut), right fist pours the bottle over his tilted left eye
for f, lc in ((145, (0.30, 0.14, 1.72)), (175, (0.26, 0.10, 1.86)), (230, (0.26, 0.10, 1.87)), (262, (0.28, 0.12, 1.80))):
    M.hand_local('L', f, lc, (0.3, -0.5, -0.8), (0.0, 1.0, 0.0), 1.0, 'out'); M.grip(f, 'L', 'fist')
M.rest('R', 145); M.grip(145, 'R', 'relaxed')
M.body(145, -2, -14, 0, -16); M.body(200, -2, -18, 0, -20); M.body(262, -1, -12, 0, -14)
for f, e, r in ((145, 'squint', 6), (180, 'hurt', 6), (220, 'exhale', 8), (250, 'squint', 6)):
    M.fb(f, e, r)
# S5 (364-474) flicks the sliver off his fingertip, shrugs on "nothing", grins, picks the rod up and recasts
M.rest('R', 364); M.rest('L', 364); M.grip(364, 'R', 'relaxed'); M.grip(364, 'L', 'relaxed')
M.rest('R', 380); M.rest('L', 380); M.rest('L', 426)
rodhand(424, (0.40, -0.20, 1.08), (0.5, 0.2, -0.85), (0.0, 1.0, 0.0)); rodhand(440, (0.36, -0.20, 1.36), (0.1, 0.3, -1.0), (0.0, 1.0, 0.1))
rodhand(456, (0.48, -0.18, 1.12), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0)); rodhand(474, (0.44, -0.20, 1.04), (0.6, 0.2, -0.8), (0.0, 1.0, 0.0))
M.body(364, 2, 4, -6); M.body(392, 1, -2, 0, 6); M.body(404, 1, 4, 4, -2); M.body(424, 3, 6, 8); M.body(474, 3, 2, 6)
EXTRA = {'shrug': (392, 412)}
for f, e, r in ((364, 'knowing', 6), (392, 'halfsmile', 5), (404, 'grin', 6), (440, 'calm', 8)):
    M.fb(f, e, r)
# shrug: both shoulders up on "nothing"
def key_shoulders(f, up):
    for s in ('Left', 'Right'):
        pb = M_RIG.pose.bones[P + s + 'Shoulder']; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((0, 0, math.radians(up * (1 if s == 'Left' else -1))), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)
for f, u in ((1, 0), (390, 0), (398, 9), (408, 9), (418, 0)): key_shoulders(f, u)
# ================================================================ S6-S7 bedroom: calendar (4 pages flip), MAIN wakes with a headache
CAL = OB['Calendar']
sc.frame_set(500); dg_ = bpy.context.evaluated_depsgraph_get()
hit, hp_, hn_, *_ = sc.ray_cast(dg_, V((80.35, 0.8, 1.62)), V((0, 1, 0)))
print('CAL WALL', hit, hp_)
CAL.location = V((80.35, (hp_.y - 0.03) if hit else 2.25, 1.62)); CAL.rotation_euler = (0, 0, 0)
for i in range(3):                                   # pages 0..2 tear up-and-over, page 3 (AUGUST) stays
    hg = OB[f'CalHinge{3 - i}'] if False else OB[f'CalHinge{i}']
for i in range(4):
    OB[f'CalHinge{i}'].location.y = -0.004 * i
order = [3, 2, 1, 0]
# front-most page is the highest index (closest to camera); flip front pages away in sequence MAY->JUNE->JULY->AUGUST
for i in range(4): OB[f'CalHinge{i}'].location.y = -0.004 * (4 - i)   # page 0 (MAY) front
for i, f0 in enumerate((T(8.30), T(8.62), T(8.94))):
    hg = OB[f'CalHinge{i}']
    for f, a in ((1, 0.0), (f0, 0.0), (f0 + 9, 120.0), (f0 + 14, 178.0)):
        hg.rotation_euler = (math.radians(-a), 0, 0); hg.keyframe_insert('rotation_euler', frame=f)
    vis(hg, [(1, f0 + 14)])
vis(CAL, [(475, 574)])
for i in range(4):                                   # page backs are plain paper (no mirrored month name)
    m_ = OB[f'CalPage{i}'].data.materials[0]; Nm = m_.node_tree.nodes; Lm = m_.node_tree.links
    pb_ = Nm['Principled BSDF']; geo = Nm.new('ShaderNodeNewGeometry'); src_ = pb_.inputs['Base Color'].links[0].from_socket
    mx_ = Nm.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; Lm.new(geo.outputs['Backfacing'], mx_.inputs['Factor'])
    Lm.new(src_, mx_.inputs[6]); mx_.inputs[7].default_value = (0.93, 0.92, 0.89, 1); Lm.new(mx_.outputs[2], pb_.inputs['Base Color'])
    if pb_.inputs['Emission Color'].links: Lm.new(mx_.outputs[2], pb_.inputs['Emission Color'])
# MAIN in bed (595-726): eyes shut -> wince awake on "waking up" -> right palm hovers over the forehead on "headaches"
M.rest('R', 475); M.rest('L', 475); M.grip(475, 'R', 'relaxed'); M.grip(475, 'L', 'relaxed')
M.rest('R', 575); M.rest('L', 575); M.grip(575, 'R', 'relaxed'); M.grip(575, 'L', 'relaxed')
M.rest('R', 595); M.rest('L', 595); M.grip(595, 'R', 'relaxed'); M.grip(595, 'L', 'relaxed')
M.body(475, 0, 0, 0); M.body(520, 0, 0, 2); M.body(575, 0, 0, 0); M.body(595, 0, 0, 0); M.body(626, 0, -6, -8); M.body(660, 2, -10, -14, -4); M.body(700, 2, -12, -10, -4); M.body(726, 2, -10, -12, -3)
for f, lc in ((650, (0.10, -0.06, 1.70)), (668, (0.12, -0.05, 1.72)), (700, (0.12, -0.05, 1.715)), (726, (0.11, -0.05, 1.71))):
    M.hand_local('R', f, lc, (-0.2, 0.9, 0.4), (0.9, 0.0, -0.3), 1.0, 'high'); M.grip(f, 'R', 'cup')
for f, e, r in ((475, 'neutral', 2), (575, 'neutral', 2), (595, 'neutral', 2), (626, 'squint', 8), (650, 'hurt', 6), (668, 'concern_peak', 6), (700, 'hurt', 8)):
    M.fb(f, e, r)
# ================================================================ S8-S10 clinic
# S8 (727-864): squints at the chart from the stool; S10 (1018-1149) the doctor shines the penlight into his left eye
def seat_hands(ch, f, z=0.60, fwd=0.30, out=0.12):
    for s, sg in (('R', -1), ('L', 1)):
        ch.hand_local(s, f, (fwd, sg * out, z), (1, 0, -0.3), (0, 0, -1), 1.0, 'seat'); ch.grip(f, s, 'rest')
for f in (727, 800, 864, 1018, 1149): seat_hands(M, f, z=0.60, fwd=0.24, out=0.17)
M.body(727, 4, 2, 0); M.body(760, 8, -2, 2, 2); M.body(800, 10, -4, -2, 3); M.body(840, 12, -2, 2); M.body(864, 12, -3, 0)
M.body(1018, 4, -4, 18, -4); M.body(1060, 4, -6, 24, -4); M.body(1110, 3, -6, 26, -3); M.body(1149, 3, -6, 24, -3)
for f, e, r in ((727, 'focus', 6), (760, 'squint', 6), (800, 'concern', 6), (840, 'squint', 6), (1018, 'concern', 6), (1060, 'calm', 8), (1110, 'concern', 6)):
    M.fb(f, e, r)
W.rest('R', 1); W.rest('L', 1); W.grip(1, 'R', 'relaxed'); W.grip(1, 'L', 'relaxed')
W.body(1, 2, 4, 8); W.body(800, 2, 6, -6); W.body(864, 2, 4, 4)
W.body(1018, 12, 8, 0); W.body(1060, 14, 9, 4); W.body(1110, 14, 8, 2); W.body(1130, 12, 4, 0); W.body(1149, 12, 3, 0)
sc.frame_set(1060)
for f, d in ((1018, 0.0), (1040, 0.0), (1060, 0.015), (1100, 0.0), (1149, 0.01)):
    W.hand_local('R', f, (0.40, -0.12, 1.22 + d), (0.75, 0.25, 0.1), (0.0, 0.5, -0.85), 1.0, 'low'); W.grip(f, 'R', 'fist')
W.hand_local('L', 1018, (0.24, 0.16, 0.92), (0.2, 0.1, -1.0), (0.0, -1.0, 0.0), 1.0, 'low'); W.grip(1018, 'L', 'relaxed'); W.rest('L', 1019)
for f, e, r in ((1, 'calm', 4), (800, 'focus', 8), (1018, 'focus', 6), (1100, 'concentrate', 6), (T(19.34), 'aha', 5), (1149, 'browsup_peak', 4)):
    W.fb(f, e, r)
W.BLINKS = [200, 700, 900, 1030, 1120, 1575, 1880]
for f, e, r in ((1240, 'surprise', 4), (1444, 'concern_peak', 6), (1475, 'hurt', 6)): M.fb(f, e, r)
M.body(1444, 3, -6, -4, 1); M.body(1500, 4, -7, -5, 2)
for f, e, r in ((1851, 'calm', 6), (1878, 'warm', 8)): W.fb(f, e, r)
M.lid_hold.update({1691: (0.0, 0.0), 1697: (0.55, 0.30), 1750: (0.5, 0.25), 1761: (0.0, 0.0)})
M.BLINKS += [1300, 1915, 1990]
for f, args in ((1200, (4, -4, 0, 0)), (1261, (2, -8, -6, 0)), (1300, (3, -6, -4, 1)), (1353, (3, -6, -4, 0)), (1691, (6, -10, -4, 4)),
                (1725, (5, -8, -6, 3)), (1760, (5, -8, -6, 2)), (1900, (2, -4, -12, 0)), (1950, (1, -2, -15, -2)), (FEND, (1, -2, -16, -2))):
    M.body(f, *args)
for f, e, r in ((1261, 'surprise', 4), (1290, 'concern_peak', 6), (1330, 'concern', 6), (1691, 'hurt', 4), (1720, 'concern_peak', 6),
                (1900, 'exhale', 6), (1925, 'calm_closed', 8), (1955, 'halfsmile_closed', 10), (1985, 'calm_closed', 10)):
    M.fb(f, e, r)
W.rest('R', 1160); W.rest('L', 1160); W.grip(1160, 'R', 'relaxed')
for f, e, r in ((1531, 'concentrate', 6), (1580, 'focus', 6), (1900, 'warm', 8)):
    W.fb(f, e, r)
W.body(1531, 12, 4, 0); W.body(1620, 12, 6, 2)
vis(PEN, [(1018, 1149)])

# v203 (director review): in the clinic MAIN's hair read charcoal-grey / clay under the stronger key -> from f727 (MAIN is only
# in the clinic after that) a darker hair tint, rougher and with less specular sheen; river + bed shots unchanged.
_hm = bpy.data.materials['Main_Hair'].node_tree; _HN = _hm.nodes
HAIR_DARK = {('Map Range.001', 'To Min'): 0.10, ('Map Range.001', 'To Max'): 0.22, ('Map Range', 'To Min'): 0.55, ('Map Range', 'To Max'): 0.85,
             ('Principled BSDF', 'Specular IOR Level'): 0.15}
for (nn, sock), dark in HAIR_DARK.items():
    so = _HN[nn].inputs[sock]; base_v = so.default_value
    for f, v in ((1, base_v), (726, base_v), (727, dark), (FEND, dark)):
        so.default_value = v; so.keyframe_insert('default_value', frame=f)
for fc in iter_fcurves(_hm.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
exec(open(os.path.join(HERE, 'strand_main.py')).read())
# ---------------------------------------------------------------- finish the cast
M.finish(FEND, 7); W.finish(FEND, 11)
# props: rod in the right fist (S1-S2, S5 from f424); forked rest during S3-S4; bottle in the fist S3; bark chip on the finger S5
def bind_dir(o, ch, side, f, dirw):
    c, R3 = palm_frame(ch, side, f); z = V(dirw).normalized(); x = z.cross(V((0, 0, 1))).normalized(); y = z.cross(x)
    o.matrix_world = Matrix.Translation(c) @ Matrix((x, y, z)).transposed().to_4x4(); bpy.context.view_layer.update()
    return child_of(o, ch.rig, P + ('Right' if side == 'R' else 'Left') + 'Hand', f)
c_rod1 = bind_dir(ROD, M, 'R', 30, (0.25, 0.75, 0.55))
sc.frame_set(1)
REST_M = Matrix.Translation(R0 + V((0.55, 0.30, 0.55))) @ Euler((math.radians(-58), 0, math.radians(-10))).to_matrix().to_4x4()
c_rod1.influence = 1.0; c_rod1.keyframe_insert('influence', frame=144); c_rod1.influence = 0.0; c_rod1.keyframe_insert('influence', frame=145)
c_rod1.keyframe_insert('influence', frame=423); c_rod1.influence = 1.0; c_rod1.keyframe_insert('influence', frame=424)
for fc in iter_fcurves(ROD.animation_data.action) if ROD.animation_data else []:
    pass
# when the constraint is off, the rod's own transform (inverse-corrected) shows: key it to the rest pose there
ROD.keyframe_insert('location', frame=1); ROD.keyframe_insert('rotation_euler', frame=1)
set_interp(ROD, 'CONSTANT')
for fc in iter_fcurves(ROD.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# forked stick under the rod while it rests
stick = OB.new('RodRest', None)
c_bot = bind(BOT, M, 'L', 175, 1.0, Euler((math.radians(-120), math.radians(40), 0)).to_matrix().to_4x4())
show_ranges = None
vis(BOT, [(145, 273)])
# pour stream from the bottle mouth (cap side, local +Z after the -120 deg tilt) toward the eye, only while tilted
STREAM.parent = BOT; STREAM.matrix_parent_inverse = Matrix(); STREAM.location = (0, 0, 0.12); STREAM.rotation_euler = (0, 0, 0)
vis(STREAM, [(182, 236)])
_wm = STREAM.data.materials[0].node_tree.nodes['Principled BSDF']
_wm.inputs['Transmission Weight'].default_value = 0.55; _wm.inputs['Base Color'].default_value = (*srgb('#BFEFFF'), 1)
_wm.inputs['Emission Color'].default_value = (*srgb('#9FE6FF'), 1); _wm.inputs['Emission Strength'].default_value = 0.6
STREAM.scale = (1.0, 1.0, 0.75)
_cap = OB['BottleCap']; _cap.animation_data_clear(); key_hide(_cap, 1, True)     # cap off while pouring (never shown)
BK = OB['BarkSliver']
# bobber + line (S1 lands at f60, S5 recast lands f470)
BOB = OB['Bobber']; LINE = OB['FishLine']
for i, hk in enumerate([m for m in LINE.modifiers if m.type == 'HOOK']):
    hk.vertex_indices_set([i])
TIP = OB['RodTip']
sc.frame_set(30); bpy.context.view_layer.update(); tip30 = TIP.matrix_world.translation.copy()
water_pt = R0 + V((0.9, 3.6, -0.16))
for f, p in ((1, water_pt), (20, water_pt + V((0, 0, -0.015))), (34, water_pt), (60, water_pt), (68, water_pt + V((0, 0, -0.02))),
             (76, water_pt), (144, water_pt + V((0.05, 0.02, 0))), (440, water_pt + V((0.05, 0.02, 0))), (456, tip30), (470, water_pt + V((-0.3, 0.2, 0))),
             (478, water_pt + V((-0.3, 0.2, -0.02))), (490, water_pt + V((-0.3, 0.2, 0)))):
    BOB.location = p; BOB.keyframe_insert('location', frame=f)
vis(BOB, [(1, 144), (364, 474)]); vis(LINE, [(1, 144), (364, 474)])
for o in (ROD,): pass
vis(ROD, [(1, 144), (424, 474)])
# branch: pivot on the tree side at head height, swings into his left eye on "struck" (f42), then springs back
BRP = OB['BranchPivot']
sc.frame_set(42); hd = M.head(42, 0.02, 0.10)
pivot = R0 + V((-1.10, 0.05, 1.95)); BRP.location = pivot
aim = (hd - pivot); yaw_hit = math.atan2(aim.y, aim.x); pitch_hit = -math.atan2(aim.z, V((aim.x, aim.y)).length)
for f, dyaw, dp in ((1, 0.95, -0.30), (12, 0.97, -0.31), (24, 0.85, -0.25), (32, 0.55, -0.12), (38, 0.18, -0.03), (42, 0.0, 0.0), (46, -0.10, 0.02), (54, -0.42, 0.05),
                    (64, -0.30, 0.04), (76, -0.38, 0.05), (88, -0.36, 0.05), (144, -0.37, 0.05)):
    BRP.rotation_euler = (0, pitch_hit + dp, yaw_hit + dyaw); BRP.keyframe_insert('rotation_euler', frame=f)
BRP.scale = (aim.length / 1.25,) * 3; BRP.keyframe_insert('scale', frame=1)
bpy.data.curves['BranchCurve'].bevel_depth = 0.026
import random as _rr
_r = _rr.Random(9); _lm = bpy.data.meshes['LeafMesh']
for _i in range(70):
    _t = 0.10 + 0.9 * _r.random(); _lf_ = OB.new(f'LeafX{_i:02d}', _lm); bpy.data.collections['PROPS'].objects.link(_lf_); _lf_.parent = OB['Branch']
    _lf_.location = (1.25 * _t, _r.uniform(-0.09, 0.09), -0.07 * math.sin(_t * math.pi) + _r.uniform(-0.06, 0.06))
    _s = _r.uniform(0.7, 1.1); _lf_.scale = (_s, _s, _s); _lf_.rotation_euler = (_r.uniform(-0.8, 0.8), _r.uniform(-0.6, 0.3), _r.uniform(-3.0, 3.0))
vis(BRP, [(1, 474)])
for _lf in [o for o in OB if o.name.startswith('Leaf') and o.parent and o.parent.name == 'Branch']: _lf.scale = tuple(x * 1.1 for x in _lf.scale)
# water ripple drift
wm = bpy.data.materials['RV_water_m'].node_tree.nodes['RIPPLE_MAP']
for f, x in ((1, 0.0), (FEND, 3.0)):
    wm.inputs['Location'].default_value = (x, x * 0.4, 0); wm.inputs['Location'].keyframe_insert('default_value', frame=f)
for fc in iter_fcurves(bpy.data.materials['RV_water_m'].node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

c_pen = bind(PEN, W, 'R', 1060, 1.0)
# visibility: MAIN hidden in pure-eye-macro shots (he is far away anyway), WOMAN only in the clinic
def char_vis(coll_name, ranges):
    names = [o.name for o in bpy.data.collections[coll_name].all_objects if o.type in ('MESH', 'CURVES')]
    for nm_ in names: vis(OB[nm_], ranges)
char_vis('MAIN', [(1, FEND)])
for f_ in (740, 820, 1040): print('MAINHEAD', f_, M.head(f_, 0, 0))
char_vis('WOMAN', [(1018, 1149), (1240, 1353), (1444, 1500), (1531, 1620), (1691, 1760), (1851, FEND)])   # not before "a doctor" (16.9 s)

# ================================================================ eye macro (S4, S11-S15)
LID = OB['EyeLidUpper']; BROW = OB['BrowCtl']
def klid(keys):
    for f, v in keys: LID.rotation_euler.x = v; LID.keyframe_insert('rotation_euler', index=0, frame=f)
def kbrow(keys):
    for f, z in keys:
        BROW.location.z = z; BROW.location.y = -0.12 * z; BROW.keyframe_insert('location', index=2, frame=f); BROW.keyframe_insert('location', index=1, frame=f)
OPEN, WIDE, CLOSED = -0.40, -0.66, 0.37
klid([(1, OPEN), (263, -0.30), (280, -0.28), (300, CLOSED), (306, CLOSED), (314, -0.32), (340, -0.34), (363, -0.34),
      (1150, OPEN), (1175, OPEN), (1200, WIDE), (1353, WIDE), (1354, WIDE), (1554, WIDE), (1555, WIDE), (1899, WIDE),
      (1900, -0.5), (1940, OPEN), (1960, CLOSED), (1966, CLOSED), (1976, OPEN), (FEND, OPEN)])
kbrow([(1, 0.004), (263, -0.004), (300, -0.01), (330, 0.0), (1150, 0.004), (1200, 0.03), (1899, 0.03), (1900, 0.01), (1940, 0.004), (FEND, 0.006)])
for fc in iter_fcurves(LID.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (363, 1899): k.interpolation = 'CONSTANT'
# seed: on the upper sclera just under the open lid margin (hidden at OPEN, exposed at WIDE)
SEEDP = OB['SeedPivot']; SEED = OB['Seed']; ROOTO = OB['SeedRoot']; SPROUT = OB['Sprout']
d = V((-0.55, -0.83, -0.22)).normalized(); seed_pos = E + d * 0.128     # v207: low on the visible sclera so the drooped upper lid (S123/S13) never covers it
up_t = V((0, 0, 1)) - d * d.z; up_t.normalize()
Rs = Matrix((up_t.cross(d), up_t, d)).transposed()     # x across the eye, z = outward normal
Mseed = Matrix.Translation(seed_pos) @ (Rs @ Matrix.Rotation(math.radians(-90), 3, 'Z')).to_4x4()
SEEDP.matrix_world = Mseed
for f in (1, 1640): SEEDP.keyframe_insert('location', frame=f); SEEDP.keyframe_insert('rotation_euler', frame=f)
# the needle tip slides under the seed (1640) and lifts it away from the eye, root pulling out of the tissue
lift_dir = (d * 0.6 + V((0.5, -0.6, 0.2))).normalized()
for f, k in ((1655, 0.004), (1680, 0.05), (1720, 0.11), (1780, 0.13), (1899, 0.135)):
    SEEDP.location = seed_pos + lift_dir * k; SEEDP.keyframe_insert('location', frame=f)
vis(SEEDP, [(1150, 1239), (1354, 1443), (1501, 1530), (1621, 1690), (1761, 1850)])
# seed hidden in S4 except a glint as it slips under the lid (rewatch detail): visible only 263-298
for o in (SEED,): vis(o, [(1150, 1239), (1354, 1443), (1501, 1530), (1621, 1690), (1761, 1850)])
# germination (S12): swell, root + sprout grow
SEED.data.transform(Matrix.Scale(2.0, 4))
# seed highlight = its own rim glowing lime (material rim), only while the VO names it (0.3 s fades); replaces the compositor outline
_sm = SEED.data.materials[0]; _SN = _sm.node_tree.nodes; _SL = _sm.node_tree.links; _sp = _SN['Principled BSDF']
# v207: pale husk colour so the seed separates from MAIN's brown iris even when not glowing
for _el, _c in zip(_SN['Color Ramp'].color_ramp.elements, ('#B89A62', '#E6D3A3', '#F2E6C4', '#F7EFD8')): _el.color = (*srgb(_c), 1)
_lw = _SN.new('ShaderNodeLayerWeight'); _lw.inputs['Blend'].default_value = 0.45
_gv = _SN.new('ShaderNodeValue'); _gv.name = 'SEEDGLOW'
_mul = _SN.new('ShaderNodeMath'); _mul.operation = 'MULTIPLY'; _SL.new(_lw.outputs['Facing'], _mul.inputs[0]); _SL.new(_gv.outputs[0], _mul.inputs[1])
_mul2 = _SN.new('ShaderNodeMath'); _mul2.operation = 'MULTIPLY'; _SL.new(_mul.outputs[0], _mul2.inputs[0]); _mul2.inputs[1].default_value = 14.0
_sp.inputs['Emission Color'].default_value = (*srgb('#B6FF3A'), 1); _SL.new(_mul2.outputs[0], _sp.inputs['Emission Strength'])
for _f, _v in ((1, 0), (T(19.96) - 18, 0), (T(19.96), 1), (T(21.2), 1), (T(21.2) + 18, 0), (T(24.84) - 18, 0), (T(24.84), 1), (T(25.4), 1), (T(25.4) + 18, 0)):
    _gv.outputs[0].default_value = _v; _gv.outputs[0].keyframe_insert('default_value', frame=_f)      # v207: on MAIN's real eye the seed reads at ~6 mm (root stays 3 mm)
for f, s in ((1, 1.0), (1400, 1.0), (1440, 1.25), (1899, 1.25)):
    SEED.scale = (s, s * 1.05, s); SEED.keyframe_insert('scale', frame=f)
rc = ROOTO.data; stc = SPROUT.data
rc.bevel_factor_mapping_end = 'SPLINE'; stc.bevel_factor_mapping_end = 'SPLINE'
for f, v in ((1, 0.0), (1420, 0.0), (1520, 1.0)): rc.bevel_factor_end = v; rc.keyframe_insert('bevel_factor_end', frame=f)
for f, v in ((1, 0.0), (1460, 0.0), (1515, 1.0)): stc.bevel_factor_end = v; stc.keyframe_insert('bevel_factor_end', frame=f)
for lf in (OB['SproutLeaf0'], OB['SproutLeaf1']):
    for f, s in ((1, 0.001), (1505, 0.001), (1525, 0.13), (1530, 0.12)):
        lf.scale = (s, s, s); lf.keyframe_insert('scale', frame=f)
for o in (ROOTO, SPROUT, OB['SproutLeaf0'], OB['SproutLeaf1']): vis(o, [(1354, 1443), (1501, 1530), (1621, 1690), (1761, 1850)])
_strands = strand_main(OB['Main_Hair'], M_RIG); vis(_strands, [(727, FEND)])
# bark sliver on the lower lid lashes (S4): washed out by the rinse, slides off and drops
BK.parent = None
bk0 = E + V((0.03, -0.122, -0.062)); bk1 = E + V((0.06, -0.17, -0.12)); bk2 = E + V((0.09, -0.24, -0.45))
BK.rotation_euler = (math.radians(10), math.radians(-20), math.radians(15))
for f, p in ((263, bk0), (318, bk0), (336, bk1), (352, bk2)):
    BK.location = p; BK.keyframe_insert('location', frame=f)
vis(BK, [(274, 352)])
for i, dr in enumerate(OB[f'RinseDrop{i}'] for i in range(7)):
    f0 = 263 + i * 7; st = E + V((-0.08 + 0.03 * i, -0.17, 0.30)); en = E + V((-0.06 + 0.025 * i, -0.135, 0.02 - 0.02 * (i % 3)))
    for f, p in ((f0, st), (f0 + 10, en), (f0 + 26, en + V((0.01, -0.02, -0.16)))):
        dr.location = p; dr.keyframe_insert('location', frame=f)
    vis(dr, [(f0, f0 + 26)])
# needle (S13): enters from frame right, tip under the seed at 1640, lifts with it; exits by 1899
NEED = OB['NeedleRig']
def need_at(f, tip):
    NEED.matrix_world = Matrix.Translation(tip + V((0.30, -0.02, 0.0)).normalized() * 0.30) @ Euler((0, math.radians(12), math.radians(-8))).to_matrix().to_4x4()
    NEED.location = tip + (NEED.matrix_world.to_3x3() @ V((0.30, 0, 0)))
    NEED.keyframe_insert('location', frame=f); NEED.keyframe_insert('rotation_euler', frame=f)
for f, tip in ((1560, seed_pos + V((0.40, -0.10, 0.06))), (1610, seed_pos + V((0.08, -0.03, 0.01))), (1640, seed_pos + V((0.004, -0.004, 0.0))),
               (1655, seed_pos + lift_dir * 0.004), (1680, seed_pos + lift_dir * 0.05), (1720, seed_pos + lift_dir * 0.11),
               (1780, seed_pos + lift_dir * 0.13), (1899, seed_pos + lift_dir * 0.135)):
    need_at(f, tip)
vis(NEED, [(1621, 1690), (1761, 1850)])
# ruler + 3 mm bracket beside the lifted seed (S14, on "three" 29.24 s)
RUL = OB['Ruler']; sc.frame_set(1780)
sp1780 = seed_pos + lift_dir * 0.13
RUL.matrix_world = Matrix.Translation(sp1780 + up_t * 0.032 + V((0.022, -0.02, 0))) @ Matrix.Rotation(math.radians(-90), 4, 'Y')
for _n in ('Label3mm', 'BrkTop', 'BrkL', 'BrkR'): OB[_n].hide_render = OB[_n].hide_viewport = True
LBL_ = OB['Label3mm']; LBL_.rotation_euler = (Matrix.Rotation(math.radians(90), 3, 'Y') @ Matrix.Rotation(math.radians(90), 3, 'X')).to_euler()
LBL_.location = (-0.005, -0.004, 0.055)
for f, s in ((1, 0.001), (T(29.0), 0.001), (T(29.0) + 8, 0.72), (T(29.0) + 12, 0.62), (1899, 0.62)):
    RUL.scale = (s, s, s); RUL.keyframe_insert('scale', frame=f)
vis(RUL, [])
for _n in ('Label3mm', 'BrkTop', 'BrkL', 'BrkR'):            # no flat text / bracket (director audit): after vis(RUL) re-keyed the children
    _o = OB[_n]; _o.animation_data_clear(); key_hide(_o, 1, True)
# lime ring on the seed ("seed" 20.38 s) and on the wound ("tissue" 30.9 s)
# v205 (client rule Dec 28): NO rings/circles. The seed ring and the headache throb rings are removed; highlights are the subject's
# own outline glow (compositor, camera_grade.py) only while the VO names it.
for _n in ['RingSeed'] + [f'Throb{i}' for i in range(3)]:
    _o = OB[_n]; _o.animation_data_clear(); key_hide(_o, 1, True)
# v207 (director final review): the close-ups are MAIN's own face. The macro props keep their animation in the old 10x eye space
# and are parented to EyeAnchor, which maps that space onto MAIN's left eye (scale 0.1, gaze = his forward) and follows his head bone.
ANCH = OB.new('EyeAnchor', None); bpy.data.collections['PROPS'].objects.link(ANCH); ANCH.location = E; bpy.context.view_layer.update()
_inv0 = ANCH.matrix_world.inverted()
_props = [SEEDP, BK, NEED, RUL] + [OB[f'RinseDrop{i}'] for i in range(7)]
for o in _props:
    o.parent = ANCH; o.matrix_parent_inverse = _inv0.copy()
_fb = 1200; sc.frame_set(_fb); bpy.context.view_layer.update()
_ec = M_RIG.matrix_world @ M_RIG.pose.bones[P + 'LeftEye'].head
_R3 = OB['MAIN_ROOT'].matrix_world.to_3x3().normalized()
_fw, _lf, _up = _R3 @ V((1, 0, 0)), _R3 @ V((0, 1, 0)), V((0, 0, 1))
_Rm = Matrix((_lf, -_fw, _up)).transposed()
ANCH.matrix_world = Matrix.Translation(_ec) @ _Rm.to_4x4() @ Matrix.Scale(0.1, 4)
bpy.context.view_layer.update()
child_of(ANCH, M_RIG, P + 'Head', _fb)
# ================================================================ world: HDRI only in river frames
mix = sc.world.node_tree.nodes['RIVER_MIX']
for f, v in ((1, 1.0), (474, 1.0), (475, 0.0)):
    mix.inputs[0].default_value = v; mix.inputs[0].keyframe_insert('default_value', frame=f)
for fc in iter_fcurves(sc.world.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# set visibility per shot ranges (cheaper BVH, no light leaks)
def ranges_for(setname):
    rr = []
    for s, (a, b) in SH.items():
        if SET_OF[s] == setname:
            if rr and rr[-1][1] == a - 1: rr[-1] = (rr[-1][0], b)
            else: rr.append((a, b))
    return rr
for cn, setname in (('RIVER', 'RIVER'), ('BED', 'BED'), ('EXAM', 'EXAM'), ('EYE', 'EYE')):
    rr = ranges_for(setname)
    for nm_ in [o.name for o in bpy.data.collections[cn].all_objects]:
        o = OB[nm_]
        if o.hide_render: continue
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action)): continue
        vis(o, rr)
for nm_ in ('MissingMuscleSlot', 'SlotRecess', 'GhostLevator', 'SlingCurve', 'RingLid', 'RingBrow', 'RingAlarm', 'Frontalis', 'TissueBed'):
    if OB.get(nm_):
        o = OB[nm_]
        if o.animation_data: o.animation_data_clear()
        o.hide_render = o.hide_viewport = True
for o in OB:
    if o.name.startswith('modern_arm_chair') or o.name == 'EX_patient_chair':
        o.hide_render = o.hide_viewport = True
        if o.animation_data: o.animation_data_clear()
for n_ in ('EX_eyechart', 'EX_chart_frame'):
    if OB.get(n_): OB[n_].hide_render = OB[n_].hide_viewport = True
bpy.ops.mesh.primitive_plane_add(size=1); CHP = bpy.context.object; CHP.name = 'EyeChartNL'
for c_ in list(CHP.users_collection): c_.objects.unlink(CHP)
bpy.data.collections['EXAM'].objects.link(CHP)
_n = V((-0.62, -0.78, 0)).normalized(); _u = V((-_n.y, _n.x, 0))          # faces between MAIN and the two-shot camera
CHP.scale = (0.6, 0.9, 1); CHP.matrix_world = Matrix.Translation((20.55, 0.85, 1.42)) @ Matrix(((_u.x, 0, _n.x, 0), (_u.y, 0, _n.y, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((0.45, 0.675, 1, 1))
CHP.data.materials.append(bpy.data.materials['EyeChart_m'])
_stm = bpy.data.materials.new('ChartStand'); _stm.use_nodes = True; _sp = _stm.node_tree.nodes['Principled BSDF']
_sp.inputs['Base Color'].default_value = (*srgb('#2B2F33'), 1); _sp.inputs['Metallic'].default_value = 0.8; _sp.inputs['Roughness'].default_value = 0.35
_bc = V((20.55, 0.85, 1.42)) - _n * 0.02
for _nm, _sz, _loc in (('ChartBoard', (0.03, 0.49, 0.72), tuple(_bc)), ('ChartPole', (0.03, 0.03, 1.08), (_bc.x - _n.x * 0.02, _bc.y - _n.y * 0.02, 0.54)),
                       ('ChartBase', (0.40, 0.40, 0.03), (_bc.x - _n.x * 0.02, _bc.y - _n.y * 0.02, 0.015))):
    bpy.ops.mesh.primitive_cube_add(size=1); _o = bpy.context.object; _o.name = _nm
    for c_ in list(_o.users_collection): c_.objects.unlink(_o)
    bpy.data.collections['EXAM'].objects.link(_o); _o.scale = _sz; _o.location = _loc; _o.rotation_euler = (0, 0, math.atan2(_n.y, _n.x)); _o.data.materials.append(_stm)
bpy.context.view_layer.update()
exec(open(os.path.join(HERE, 'camera_grade.py')).read())
