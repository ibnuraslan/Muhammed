"""ESC-002 v201 stage 2: the film.  blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR LABEL_DIR OUT.blend
World (sky <-> space), MAIN (performance), prop animation, the fan crowd, devices, compositor labels + grade, the camera."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import char as CH
from char import add_ik, key_ik, key_pose, grip, append_grafter

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, LBL, OUT = [os.path.abspath(x) for x in A[:4]]
PH = os.path.join(AS, 'ph')
V = Vector
FEND = 3120
rnd = random.Random(2002)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
E = V(sc['E']); ER = sc['ER']; T = V(sc['T']); CORNER = V(sc['CORNER'])
DIE = V(sc['DIE']); CAP = V(sc['CAP']); PUL = V(sc['PUL']); TR_Y, TR_Z = sc['TR']; RAIL_Y, RAIL_Z = sc['RAIL']
LAP = [V(p) for p in sc['LAP']]
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES')
# shots (film frames)
SH = {1: (1, 329), 2: (330, 551), 3: (552, 797), 4: (798, 1085), 5: (1086, 1289), 6: (1290, 1559), 7: (1560, 2069), 8: (2070, 2429),
      9: (2430, 2789), 10: (2790, FEND)}
# places: MILL 1-640, SPACE 641-1170, STADIUM 1171-2430, SPACE 2431-2800, STADIUM 2801-end
J_SPACE1, J_STAD1, J_SPACE2, J_STAD2 = 641, 1171, 2431, 2801
def place(f):
    if f < J_SPACE1: return 'mill'
    if f < J_STAD1: return 'space'
    if f < J_SPACE2: return 'stad'
    if f < J_STAD2: return 'space'
    return 'stad'

# ================================================================== world: day sky <-> space (constant switch at the jumps)
sc['space'] = 0.0
for f, v in ((1, 0), (J_SPACE1, 1), (J_STAD1, 0), (J_SPACE2, 1), (J_STAD2, 0)):
    sc['space'] = float(v); sc.keyframe_insert('["space"]', frame=f)
for fc in iter_fcurves(sc.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def drive(idb, path, expr, index=-1, var='space'):
    fc = idb.driver_add(path, index) if index >= 0 else idb.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = var; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = f'["{var}"]'
    d.expression = expr; return fc
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(110))
tsky = N.new('ShaderNodeTexEnvironment'); tsky.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); L.new(mp.outputs[0], tsky.inputs[0])
tst = N.new('ShaderNodeTexEnvironment'); tst.image = bpy.data.images.load(os.path.join(AS, 'earth', '2k_stars_milky_way.jpg')); L.new(tc.outputs['Generated'], tst.inputs[0])
stm = N.new('ShaderNodeMix'); stm.data_type = 'RGBA'; stm.blend_type = 'MULTIPLY'; stm.inputs['Factor'].default_value = 1.0
L.new(tst.outputs[0], stm.inputs[6]); stm.inputs[7].default_value = (0.55, 0.62, 0.85, 1)
mixw = N.new('ShaderNodeMix'); mixw.data_type = 'RGBA'; L.new(tsky.outputs[0], mixw.inputs[6]); L.new(stm.outputs[2], mixw.inputs[7]); L.new(mixw.outputs[2], bg.inputs['Color'])
drive(mixw.inputs['Factor'], 'default_value', 'space')
# director sky rule (v202): what the CAMERA sees is a clean aqua sky (#2CD3D9 edges/zenith, #B8D8E0 horizon glow, no clouds);
# lighting and reflections keep the HDRI, so frames without visible sky render identically to v201
gsep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], gsep.inputs[0])
gmr = N.new('ShaderNodeMapRange'); gmr.inputs['From Min'].default_value = 0.0; gmr.inputs['From Max'].default_value = 0.55
L.new(gsep.outputs['Z'], gmr.inputs['Value'])
aqua = N.new('ShaderNodeMix'); aqua.data_type = 'RGBA'; L.new(gmr.outputs['Result'], aqua.inputs['Factor'])
aqua.inputs[6].default_value = (*srgb('#B8D8E0'), 1); aqua.inputs[7].default_value = (*srgb('#2CD3D9'), 1)
lpth = N.new('ShaderNodeLightPath')
camsky = N.new('ShaderNodeMath'); camsky.operation = 'MULTIPLY'; L.new(lpth.outputs['Is Camera Ray'], camsky.inputs[0])
drive(camsky.inputs[1], 'default_value', '1 - space')
fin_w = N.new('ShaderNodeMix'); fin_w.data_type = 'RGBA'; L.new(camsky.outputs[0], fin_w.inputs['Factor'])
L.new(mixw.outputs[2], fin_w.inputs[6]); L.new(aqua.outputs[2], fin_w.inputs[7]); L.new(fin_w.outputs[2], bg.inputs['Color'])
drive(bg.inputs['Strength'], 'default_value', '1.1*(1-space) + 0.6*space')
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.angle = math.radians(1.5); sun.data.color = srgb('#FFF1DC')
sc['sunk'] = 1.0   # sun multiplier: eased down only where MAIN faces straight into the sun (the corner-flag beat)
for f, v in ((1, 1.0), (1699, 1.0), (1700, 0.55), (1805, 0.55), (1806, 1.0)):
    sc['sunk'] = v; sc.keyframe_insert('["sunk"]', frame=f)
fcs = drive(sun.data, 'energy', '(4.6*(1-space) + 5.0*space)*sunk')
v2 = fcs.driver.variables.new(); v2.name = 'sunk'; v2.targets[0].id_type = 'SCENE'; v2.targets[0].id = sc; v2.targets[0].data_path = '["sunk"]'
# sun per place: mill (skylight sun from the left), space A (lights the face toward the camera), stadium, space B
SUNK = [(1, 52, -115), (J_SPACE1, 15, 45), (J_STAD1, 48, -125), (J_SPACE2, 10, -40), (J_STAD2, 48, -125)]
for f, elev, az in SUNK:
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(az)), 'XYZ'); sun.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(sun.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# mill fill: a big soft area light through the open front so the bay reads bright and teal (never a dark opening)
mf = OB.new('MillFill', bpy.data.lights.new('MillFill', 'AREA')); C_FX.objects.link(mf); mf.data.size = 14; mf.data.energy = 2600
mf.data.color = srgb('#EAF3FF'); mf.location = (3.0, -11.0, 7.0); mf.rotation_euler = (V((3, 2, 1.5)) - V((3, -11, 7))).to_track_quat('-Z', 'Y').to_euler()
mf2 = OB.new('MillTop', bpy.data.lights.new('MillTop', 'AREA')); C_FX.objects.link(mf2); mf2.data.size = 10; mf2.data.energy = 1500
mf2.data.color = srgb('#FFF4E2'); mf2.location = (4.0, 1.0, 10.6); mf2.rotation_euler = (0, 0, 0)
for l_ in (mf, mf2):
    drive(l_.data, 'energy', f'{l_.data.energy}*(1-space)')
# light linking would be nicer; instead the mill lights are simply far from the other places

# ================================================================== MAIN
GROOT, RIGO, BODY = append_grafter(RIG, C_CH)
IKT = add_ik(RIGO, C_CH)
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
STANCES = []
def stance(f, x, y, z, yaw): STANCES.append((f, x, y, z, yaw))
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    return s[1:]
def Wl(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)
M1 = V((-0.70, 0.05, 0)); Y1 = -18          # mill: at the pour lever
M2 = V((6.15, -0.25, 0)); Y2 = -8           # mill: by the die, palm on the rail
# stadium: beside the cart rack near the SW corner flag
CART_P = LAP[0] - V((0, 0, LAP[0].z)); CART_YAW = 180.0  # the cart model's front (wheel, footwell) is its local -X: yaw 180 so it faces +X along the touchline
# ------------------------------------------------------------------ the cart, rack, spool, cutter (placed first: MAIN's stadium marks derive from them)
CARTR = OB['CartRoot']; CARTR.location = CART_P; CARTR.rotation_euler = (0, 0, math.radians(CART_YAW))
SPOOL = OB['SpoolRoot']; RACK = OB['RackRoot']; CUT = OB['CutterRoot']
cart_mesh = OB['Cart']
cart_mesh.rotation_euler = (0, 0, math.pi)   # (measured: after this turn the wheel/footwell sit at local -X, driver cushion x -0.25..+0.40, backrest +0.45, rear deck +0.8..+1.2 at z 0.82)
sc.frame_set(1); vl.update()
DECK_Z = 0.84                                 # top of the cart's rear bag deck (measured 0.82) + plate
deck = OB.new('RackDeck', bpy.data.meshes.new('RackDeck')); C_FX.objects.link(deck)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.62, 1.05, 0.05), verts=bm.verts); bm.to_mesh(deck.data); bm.free()
deck.data.materials.append(bpy.data.materials['DarkSteel']); deck.parent = CARTR
REAR = V((1.0, 0, 0))      # cart-local, centre of the rear bag deck (z 0.82)
deck.location = REAR + V((0, 0, DECK_Z - 0.025))
RACK.parent = CARTR; RACK.location = REAR + V((0, 0.08, DECK_Z)); RACK.rotation_euler = (0, 0, math.pi)
CUT.parent = CARTR; CUT.location = REAR + V((0.02, -0.36, DECK_Z)); CUT.rotation_euler = (0, 0, 0)
SP_REST = V((0, 0, 0.36))       # rack-local
SPOOL.parent = RACK
vl.update()
SPW = RACK.matrix_world @ SP_REST                 # spool centre, world, at rest
CUTW = CUT.matrix_world.translation.copy()
M3 = SPW + V((-0.70, -0.48, -SPW.z)); Y3 = 8     # beside the spool, camera side, the logo flange stays clear
M8 = CUTW + V((-0.78, -0.16, -CUTW.z)); Y8 = 2    # at the bench cutter
SEAT_L = V((0.27, 0.27, 0.38))      # cart-local: pelvis over the back of the driver cushion (top 0.76, backrest at +0.45), facing the wheel (-X)
M_FLAG = CORNER + V((-0.85, -0.55, 0)); Y_FLAG = 35     # at the corner flag (ring)
stance(1, M1.x, M1.y, 0, Y1)
stance(280, M2.x, M2.y, 0, Y2)                  # jump hidden in the pool close-up (he is off frame 270-330)
stance(640, 30, 30, -30, 0)                     # parked under the floor while in space
stance(J_STAD1, M3.x, M3.y, 0, Y3)
stance(1700, M_FLAG.x, M_FLAG.y, 0, Y_FLAG)     # jump hidden while the camera is high over the town (1640-1700)
stance(1805, SEAT_L.x, SEAT_L.y, SEAT_L.z, 180)  # seated in the cart: cart-local (GROOT is Child Of the cart in this range)
stance(2058, M8.x, M8.y, 0, Y8)   # back at the rack/cutter (hidden in the whip down 2050-2066)
stance(J_SPACE2, 30, 30, -30, 0)
stance(J_STAD2, M3.x, M3.y, 0, Y3)
BPOSE = {}; LEGS = {}; FACE = []
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
def legs(f, kind):
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'float': d = 0.0; ul = (16, 24); lg = (-26, -38); ft = (22, 26)   # v203: floating in space, knees soft
    elif kind == 'carsit': d = 0.45; ul = (84, 84); lg = (-96, -96); ft = (8, 8)   # thighs on the cushion, shins down toward the pedals
    LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return Wl(f, -0.35, sg * 0.75, 0.85)
    if kind == 'out': return Wl(f, 0.1, sg * 1.0, 1.2)
    if kind == 'high': return Wl(f, 0.25, sg * 0.95, 1.9)
    if kind == 'front': return Wl(f, 0.6, sg * 0.6, 1.0)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
CH.EXPR.update({
    'squint_glow': {'brows_down': 0.7, 'brows_angry': 0.2, 'smile_R': 0.2, 'vis_M': 0.25},
    'effort_s': {'brows_down': 0.5, 'vis_E': 0.4, 'stubborn': 0.35},
    'awe_up': {'surprised': 1.1, 'eyes_wide': 0.6, 'brows_up': 0.6, 'vis_O': 0.3},
    'present': {'happy': 0.4, 'brows_up': 0.5, 'smile': 0.2},
    'curious': {'brows_up': 0.6, 'smile_L': 0.35},
    'grin': {'happy': 0.6, 'smile': 0.25, 'brows_up': 0.4},
    'proud_s': {'happy': 0.45, 'smile': 0.15, 'brows_up': 0.35},
    'happy_peak': {'happy': 0.8, 'brows_up': 0.7, 'smile': 0.2, 'eyes_wide': 0.2},
    'focus_s': {'brows_down': 0.5, 'vis_M': 0.3, 'smile_L': 0.15},
    'wow': {'surprised': 1.2, 'eyes_wide': 0.7, 'brows_up': 0.7, 'vis_O': 0.4},
    'determined_grin': {'stubborn': 0.4, 'happy': 0.4, 'brows_down': 0.25},
    'raised_brow': {'brows_up': 0.8, 'smile_L': 0.4, 'eyes_wide': 0.2},
})
def fb(f, name, ramp=8): FACE.append((f, name, ramp))

# ------------------------------------------------------------------ S1 the pour (1-329): lever, glow, step back... (no step: he leans back), present the pool
LEV = OB['LeverRoot']; LPIV = OB['LeverPivot']; KNOB = OB['LeverKnob']
LEV.location = Wl(1, 0.40, -0.34, 0); LEV.rotation_euler = (0, 0, math.radians(Y1))
for f, a in ((1, 16), (8, 12), (40, -6), (60, -8), (150, -8), (165, -8)):
    LPIV.rotation_euler = (0, math.radians(a), 0); LPIV.keyframe_insert('rotation_euler', frame=f)
def knob_world(f):
    sc.frame_set(f); vl.update(); return KNOB.matrix_world.translation.copy()
legs(1, 'stand')
body(1, 6, 4, -14, 0, -6); body(40, 8, 2, -18, 2, -8); body(75, 5, -10, -12, 0, -4); body(110, 4, -14, -6, 2, 0)
body(150, -2, -26, 0, 0, 0); body(185, -4, -30, 6, -2, 0); body(215, 2, 6, -12, 0, -6); body(250, 4, 10, -18, 0, -8); body(300, 3, 6, -10, 0, -4)
for f in (1, 20, 40, 60, 90, 120, 150):
    kw = knob_world(f); fw = WD(f, (1, 0, 0))
    hand('R', f, kw + V((0, 0, 0.045)) - fw * 0.01, fw, V((0, 0, -1)), 1.0, 'low')
grip(RIGO, 1, 'R', 'fist'); grip(RIGO, 150, 'R', 'fist')
# release (follow-through up and back), then the open-palm present toward the pool (palm up, fingers toward the trough)
hand('R', 168, Wl(168, 0.30, -0.30, 1.10), WD(168, (0.6, 0, 0.6)), WD(168, (0, 0.3, -1)), 1.0, 'low')
grip(RIGO, 170, 'R', 'relaxed')
POOLW = V((2.6, TR_Y, TR_Z))
hand('R', 205, Wl(205, 0.48, -0.36, 1.08), WD(205, (0.85, -0.1, -0.1)), V((0, 0, 1)), 1.0, 'out')
hand('R', 245, Wl(245, 0.50, -0.38, 1.06), WD(245, (0.85, -0.1, -0.15)), V((0, 0, 1)), 1.0, 'out')
grip(RIGO, 200, 'R', 'flat'); grip(RIGO, 248, 'R', 'flat')
hand('R', 272, Wl(272, 0.20, -0.25, 0.95), WD(272, (0.2, 0, -1)), WD(272, (0, 1, 0)), 0.0)
rest('L', 1)
fb(1, 'squint_glow', 4); fb(30, 'effort_s', 8); fb(60, 'squint_glow', 8); fb(95, 'focus_s', 8); fb(130, 'squint_glow', 8)
fb(150, 'awe_up', 6); fb(180, 'wow', 8); fb(205, 'present', 8); fb(240, 'grin', 8)
# ------------------------------------------------------------------ S2 draw the wire (330-551): palm on the rail, head follows the wire, 1 cm gesture
legs(280, 'stand')
body(280, 2, 0, -10, 0, 0); body(330, 2, 2, -20, 0, -4); body(380, 1, 0, 6, 2, 4); body(420, 0, -2, 22, 0, 8); body(460, 2, 4, 10, -2, 2); body(520, 2, 0, -14, 0, -4)
RAILP = lambda f: V((Wl(f, 0.20, 0, 0).x, RAIL_Y, RAIL_Z + 0.036))
for f in (282, 330, 400, 470, 540):
    hand('L', f, RAILP(f), WD(f, (1, 0, 0)), V((0, 0, -1)), 1.0, 'low')
grip(RIGO, 282, 'L', 'flat'); grip(RIGO, 540, 'L', 'flat')
rest('R', 282)
# 1 cm gesture: right hand up beside his face, thumb-index gap (pinch preset, opened by the IK pose), 455-540
hand('R', 445, Wl(445, 0.32, -0.12, 1.42), WD(445, (0.3, 0.2, 1)), WD(445, (-1, 0, 0.1)), 1.0, 'out')
hand('R', 460, Wl(460, 0.36, -0.10, 1.50), WD(460, (0.2, 0.25, 1)), WD(460, (-1, 0, 0.0)), 1.0, 'out')
hand('R', 535, Wl(535, 0.36, -0.10, 1.50), WD(535, (0.2, 0.25, 1)), WD(535, (-1, 0, 0.0)), 1.0, 'out')
grip(RIGO, 445, 'R', 'relaxed'); grip(RIGO, 458, 'R', 'pinch'); grip(RIGO, 538, 'R', 'pinch')
hand('R', 560, Wl(560, 0.15, -0.25, 0.95), WD(560, (0.1, 0, -1)), WD(560, (0, 1, 0)), 0.0)
grip(RIGO, 560, 'R', 'relaxed')
fb(282, 'curious', 6); fb(340, 'focus_s', 8); fb(400, 'raised_brow', 8); fb(440, 'curious', 8); fb(462, 'raised_brow', 6); fb(500, 'knowing', 8)
# S3 start: looks up the wire, smiles (552-640)
body(556, -2, -30, 4, 0, 0); body(600, -4, -38, 8, 2, 0); body(640, -4, -40, 8, 0, 0)
fb(556, 'awe_up', 6); fb(590, 'grin', 8)
# v203 (director: a character on screen at least every 2 s): in both space sequences MAIN floats in the left foreground,
# camera-locked (root + hands keyed per frame in film_cam.py), watching Earth and reacting; legs relaxed (floating), no ground
SPB = {}
legs(J_SPACE1, 'float'); legs(J_STAD1, 'stand'); legs(J_SPACE2, 'float'); legs(J_STAD2, 'stand')
for f_ in (J_SPACE1, J_SPACE2): rest('L', f_); rest('R', f_)   # arms relaxed in space (no stale world hand targets)
for f, b_ in ((J_SPACE1, (2, 4, 10, 0, 4)), (700, (0, 0, 18, 2, 6)), (760, (4, 8, 6, -2, 2)), (820, (2, 4, 20, 0, 8)), (880, (6, 10, 12, 2, 4)),
              (940, (2, 0, 24, 0, 8)), (1000, (0, -6, 8, -2, 2)), (1060, (4, 6, 16, 2, 6)), (1110, (6, 12, 10, 0, 4)), (1160, (8, 16, 6, 0, 2)),
              (J_SPACE2, (2, 4, 12, 0, 4)), (2490, (0, -2, 20, 2, 6)), (2550, (4, 6, 8, -2, 2)), (2610, (2, 2, 22, 0, 8)), (2670, (6, 8, 12, 2, 4)),
              (2730, (2, 0, 18, 0, 6)), (2790, (4, 8, 10, 0, 4))):
    body(f, *b_); SPB[f] = BPOSE.pop(f)   # keyed after the breathing pass (keeps v202's breathing identical outside space)
for f, e in ((J_SPACE1, 'awe_up'), (700, 'wow'), (760, 'curious'), (820, 'raised_brow'), (880, 'grin'), (940, 'knowing'), (1000, 'wow'),
             (1060, 'happy_peak'), (1110, 'curious'), (1150, 'grin'), (J_SPACE2, 'curious'), (2490, 'awe_up'), (2550, 'wow'), (2610, 'raised_brow'),
             (2670, 'grin'), (2730, 'happy_peak'), (2780, 'knowing')):
    fb(f, e, 8)
# ------------------------------------------------------------------ S5/S6 stadium (1171-1559): looks up, sidesteps (lean), tracks the coil, grins; pats the spool, thumbs-up, knuckle tap
for f, z in ((1, 260.0), (1171, 260.0), (1200, 120.0), (1240, 30.0), (1265, 4.0), (1276, 0.02), (1278, 0.0), (1281, 0.012), (1284, 0.0)):
    SPOOL.location = SP_REST + V((0, 0, z)); SPOOL.keyframe_insert('location', frame=f)
for f, r in ((1, 0), (1200, 120), (1276, 340), (1278, 360)):
    SPOOL.rotation_euler = (0, math.radians(r), 0); SPOOL.keyframe_insert('rotation_euler', frame=f)
# spark trail above the falling spool (emissive streak, shrinks to 0 on landing)
M_TR = emit_mat('SpoolTrail', '#FFC870', 14.0)
trl = OB.new('SpoolTrail', bpy.data.meshes.new('SpoolTrail')); C_FX.objects.link(trl)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.12, radius2=0.0, depth=1.0)
bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts); bm.to_mesh(trl.data); bm.free(); trl.data.materials.append(M_TR)
trl.parent = SPOOL; trl.location = (0, 0, 0.30); trl.visible_shadow = False
for f, s in ((1171, 30.0), (1240, 14.0), (1268, 3.0), (1277, 0.001)):
    trl.scale = (1, 1, s); trl.keyframe_insert('scale', frame=f)
show_ranges(trl, [(1171, 1277)])
legs(J_STAD1, 'stand')
body(1171, -4, -34, 10, 0, 0); body(1200, -6, -36, 4, 3, 0); body(1235, -8, -26, -6, -3, -4); body(1262, 0, -6, -16, 0, -6); body(1280, 4, 4, -22, 0, -8)
body(1300, 6, 8, -26, 2, -10); body(1345, 8, 6, -30, 0, -12); body(1390, 2, -2, -6, 2, -2); body(1440, 2, 0, 4, -2, 2); body(1480, 8, 10, -28, 0, -10); body(1530, 4, 2, -10, 0, -4)
fb(1171, 'curious', 6); fb(1200, 'awe_up', 8); fb(1240, 'wow', 6); fb(1262, 'wow', 6); fb(1282, 'grin', 6)
fb(1320, 'proud_s', 8); fb(1345, 'happy_peak', 6); fb(1380, 'present', 8); fb(1410, 'grin', 6); fb(1450, 'proud_s', 8); fb(1482, 'raised_brow', 6); fb(1510, 'happy_peak', 8)
def spool_top(f):   # the near (-X) side of the coil at chest height: palm onto the coil, never across the logo face
    sc.frame_set(f); vl.update(); return SPOOL.matrix_world @ V((-0.262, 0.0, 0.06))
rest('R', J_STAD1); rest('L', J_STAD1)
# pat (left hand flat on top of the spool rim) 1320-1360; thumbs-up with the right hand (camera side) 1380-1450; knuckle tap with the left 1470-1490
sc.frame_set(1300); vl.update()
ST = spool_top(1300)
fw = WD(1300, (1, 0, 0))
hand('L', 1300, Wl(1300, 0.25, 0.25, 1.0), fw, V((0, 0, -1)), 0.0)
hand('L', 1310, ST + V((-0.16, -0.04, 0.0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
hand('L', 1318, ST + V((-0.05, 0, 0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
for f, dz in ((1328, 0.0), (1336, 0.05), (1342, 0.0), (1350, 0.04), (1356, 0.0)):
    hand('L', f, ST + V((-0.012 - dz, 0, 0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
grip(RIGO, 1300, 'L', 'flat'); grip(RIGO, 1360, 'L', 'flat')
hand('L', 1364, ST + V((-0.18, -0.04, -0.02)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
hand('L', 1374, Wl(1374, 0.18, 0.30, 0.95), WD(1374, (0.1, 0, -1)), WD(1374, (0, -1, 0)), 0.0)
grip(RIGO, 1376, 'L', 'relaxed')
hand('R', 1376, Wl(1376, 0.30, -0.22, 1.10), WD(1376, (0.3, 0, 1)), WD(1376, (0, 1, 0)), 0.0)
hand('R', 1392, Wl(1392, 0.20, -0.30, 1.22), WD(1392, (0.6, -0.1, 0.5)), WD(1392, (0, 1, 0)), 1.0, 'low')
hand('R', 1445, Wl(1445, 0.20, -0.30, 1.23), WD(1445, (0.6, -0.1, 0.5)), WD(1445, (0, 1, 0)), 1.0, 'low')
hand('R', 1462, Wl(1462, 0.15, -0.25, 0.95), WD(1462, (0.1, 0, -1)), WD(1462, (0, 1, 0)), 0.0)
grip(RIGO, 1384, 'R', 'fist'); grip(RIGO, 1450, 'R', 'fist'); grip(RIGO, 1466, 'R', 'relaxed')
# knuckle tap on the coil side (camera side of the spool), 1470-1495
SIDE = lambda f: (SPOOL.matrix_world @ V((-0.262, 0.0, 0.13)))
sc.frame_set(1478); vl.update(); SD = SIDE(1478)
hand('L', 1468, Wl(1468, 0.25, 0.25, 1.0), WD(1468, (0.6, 0, 0.2)), WD(1468, (0, -1, 0)), 0.0)
hand('L', 1472, SD + V((-0.14, -0.02, 0.02)), V((0.3, 0.2, 1.0)), V((1, 0.1, 0)), 1.0, 'out')
hand('L', 1476, SD + V((-0.06, -0.02, 0.0)), V((0.3, 0.2, 1.0)), V((1, 0.1, 0)), 1.0, 'out')
hand('L', 1481, SD + V((-0.035, -0.02, 0.0)), V((0.3, 0.2, 1.0)), V((1, 0.1, 0)), 1.0, 'out')
hand('L', 1488, SD + V((-0.08, -0.02, 0.01)), V((0.3, 0.2, 1.0)), V((1, 0.1, 0)), 1.0, 'out')
hand('L', 1505, Wl(1505, 0.22, 0.25, 0.95), WD(1505, (0.1, 0, -1)), WD(1505, (0, -1, 0)), 0.0)
grip(RIGO, 1470, 'L', 'fist'); grip(RIGO, 1492, 'L', 'fist'); grip(RIGO, 1510, 'L', 'relaxed')
# ------------------------------------------------------------------ S7 (1560-2069): arms out to the stands, at the flag (points at the ring), seated lap, fist pump
body(1560, -2, -12, 0, 0, 0); body(1600, -4, -16, 6, 0, 0)
hand('R', 1560, Wl(1560, 0.3, -0.45, 1.25), WD(1560, (0.4, -1, 0.35)), V((0, 0, 1)), 1.0, 'out')
hand('L', 1560, Wl(1560, 0.3, 0.45, 1.25), WD(1560, (0.4, 1, 0.35)), V((0, 0, 1)), 1.0, 'out')
hand('R', 1630, Wl(1630, 0.3, -0.48, 1.30), WD(1630, (0.4, -1, 0.4)), V((0, 0, 1)), 1.0, 'out')
hand('L', 1630, Wl(1630, 0.3, 0.48, 1.30), WD(1630, (0.4, 1, 0.4)), V((0, 0, 1)), 1.0, 'out')
hand('R', 1545, Wl(1545, 0.22, -0.25, 0.95), WD(1545, (0.1, 0, -1)), WD(1545, (0, 1, 0)), 0.0)
hand('L', 1545, Wl(1545, 0.15, 0.25, 0.95), WD(1545, (0.1, 0, -1)), WD(1545, (0, -1, 0)), 0.0)
grip(RIGO, 1545, 'R', 'relaxed'); grip(RIGO, 1560, 'R', 'flat'); grip(RIGO, 1560, 'L', 'flat')
fb(1560, 'happy_peak', 8); fb(1600, 'wow', 8)
# at the corner flag: the ring is already clipped on; he crouches a little? (no) - he points at it, tugs the wire with a fist on the wire 0.5 m from the ring
RING = OB['FlagRing']
hand('R', 1700, Wl(1700, 0.30, -0.25, 1.0), WD(1700, (0.6, 0, -0.3)), WD(1700, (0, 1, 0)), 0.0)
hand('L', 1700, Wl(1700, 0.15, 0.25, 0.95), WD(1700, (0.1, 0, -1)), WD(1700, (0, -1, 0)), 0.0)
rest('L', 1701)
RINGW = CORNER + V((0, 0, 1.22))
hand('R', 1720, Wl(1720, 0.40, -0.14, 1.30), (RINGW - Wl(1720, 0.40, -0.14, 1.30)).normalized(), WD(1720, (0, 1, 0)), 1.0, 'out')
hand('R', 1790, Wl(1790, 0.42, -0.14, 1.31), (RINGW - Wl(1790, 0.42, -0.14, 1.31)).normalized(), WD(1790, (0, 1, 0)), 1.0, 'out')
grip(RIGO, 1712, 'R', 'point'); grip(RIGO, 1790, 'R', 'point')
body(1700, 6, 14, 12, 0, 6); body(1740, 8, 18, 16, 0, 6); body(1770, 4, 6, -14, 0, -2); body(1800, 4, 6, -10, 0, 0)
fb(1700, 'focus_s', 6); fb(1745, 'determined_grin', 8); fb(1780, 'grin', 6)
# seated in the cart: root follows the cart along the lap (1840-1985); legs 'carsit', hands on the wheel
legs(1805, 'carsit'); legs(2058, 'stand')
WHEEL_L = V((-0.42, 0.27, 1.02))
body(1805, 4, 0, 0, 0, 0); body(1990, -6, -4, 0, 0, 0); body(2010, -8, -10, -10, 0, 0); body(2040, -4, -4, 0, 0, 0)
fb(1805, 'determined_grin', 8); fb(1900, 'focus_s', 8); fb(1988, 'happy_peak', 6); fb(2020, 'grin', 8)
# ------------------------------------------------------------------ S8 (2070-2429): presses the cutter lever (flat palm), looks up, points up
CPIV = OB['CutterPivot']; CKNOB = OB['CutterKnob']
for f, a in ((1, 0), (2118, 0), (2134, -14), (2140, -18), (2152, -18), (2166, 0)):
    CPIV.rotation_euler = (0, math.radians(-a), 0); CPIV.keyframe_insert('rotation_euler', frame=f)
legs(2058, 'stand')
body(2058, 10, 18, 0, 0, 0); body(2110, 12, 22, 4, 0, 2); body(2150, 12, 24, 4, 0, 2); body(2180, 2, -10, 0, 0, 0); body(2230, -4, -30, 6, 0, 0)
body(2300, -6, -38, 10, 2, 0); body(2380, -6, -40, 6, -2, 0)
def cknob(f):
    sc.frame_set(f); vl.update(); return CKNOB.matrix_world.translation.copy()
hand('R', 2058, Wl(2058, 0.25, -0.25, 1.0), WD(2058, (0.6, 0, -0.3)), WD(2058, (0, 1, 0)), 0.0)
for f in (2110, 2118, 2126, 2134, 2140, 2152):
    hand('R', f, cknob(f) + V((0, 0, 0.040)), WD(f, (1, 0.0, -0.15)), V((0, 0, -1)), 1.0, 'out')
hand('R', 2170, cknob(2166) + V((0, 0, 0.14)), WD(2170, (1, 0, 0.1)), V((0, 0, -1)), 1.0, 'out')
grip(RIGO, 2100, 'R', 'flat'); grip(RIGO, 2170, 'R', 'flat')
rest('L', 2058)
hand('R', 2200, Wl(2200, 0.25, -0.20, 1.5), WD(2200, (0.4, 0, 1)), WD(2200, (0, 1, 0)), 1.0, 'high')
hand('R', 2240, Wl(2240, 0.30, -0.18, 1.75), WD(2240, (0.3, 0.05, 1)), WD(2240, (0, 1, 0)), 1.0, 'high')
hand('R', 2400, Wl(2400, 0.30, -0.18, 1.76), WD(2400, (0.3, 0.05, 1)), WD(2400, (0, 1, 0)), 1.0, 'high')
grip(RIGO, 2195, 'R', 'point'); grip(RIGO, 2400, 'R', 'point')
fb(2058, 'focus_s', 6); fb(2110, 'focus_s', 8); fb(2138, 'raised_brow', 6); fb(2170, 'curious', 8); fb(2200, 'awe_up', 8); fb(2260, 'wow', 8); fb(2330, 'grin', 8)
# ------------------------------------------------------------------ S10 (2801-end): waves up, pats the spool, proud; hand rests on the spool
legs(J_STAD2, 'stand')
body(J_STAD2, -4, -30, 8, 0, 0); body(2850, -6, -34, 4, 2, 0); body(2900, 4, 4, -20, 0, -8); body(2950, 8, 8, -28, 0, -10); body(3000, 6, 6, -24, 2, -8); body(3060, 6, 4, -26, 0, -8)
hand('L', J_STAD2, Wl(J_STAD2, 0.22, 0.25, 0.95), WD(J_STAD2, (0.1, 0, -1)), WD(J_STAD2, (0, -1, 0)), 0.0)
rest('L', J_STAD2 + 1)
hand('R', J_STAD2, Wl(J_STAD2, 0.15, -0.25, 0.95), WD(J_STAD2, (0.1, 0, -1)), WD(J_STAD2, (0, 1, 0)), 0.0)
hand('R', 2822, Wl(2822, 0.22, -0.46, 1.72), WD(2822, (0.1, -0.1, 1)), WD(2822, (1, 0, 0)), 0.0, 'high')
hand('R', 2830, Wl(2830, 0.22, -0.46, 1.72), WD(2830, (0.1, 0.1, 1)), WD(2830, (1, 0, 0)), 1.0, 'high')
for k, f in enumerate(range(2838, 2880, 8)):
    hand('R', f, Wl(f, 0.22, -0.46 - (0.06 if k % 2 else -0.05), 1.74), WD(f, (0.1, -0.2 if k % 2 else 0.15, 1)), WD(f, (1, 0, 0)), 1.0, 'high')
hand('R', 2895, Wl(2895, 0.15, -0.25, 0.95), WD(2895, (0.1, 0, -1)), WD(2895, (0, 1, 0)), 0.0)
grip(RIGO, 2825, 'R', 'flat'); grip(RIGO, 2890, 'R', 'flat'); grip(RIGO, 2900, 'R', 'relaxed')
rest('R', 2896)
ST2 = spool_top(2930)
hand('L', 2910, Wl(2910, 0.25, 0.25, 1.0), WD(2910, (1, 0, 0)), V((0, 0, -1)), 0.0)
hand('L', 2914, ST2 + V((-0.16, -0.04, 0.0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
hand('L', 2922, ST2 + V((-0.05, 0, 0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
for f, dz in ((2930, 0.0), (2938, 0.05), (2944, 0.0), (2952, 0.012)):
    hand('L', f, ST2 + V((-0.012 - dz, 0, 0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
hand('L', FEND, ST2 + V((-0.012, 0, 0)), V((0.25, 0.1, 1.0)), V((1, 0, 0)), 1.0, 'out')
grip(RIGO, 2915, 'L', 'flat'); grip(RIGO, FEND, 'L', 'flat')
fb(J_STAD2, 'grin', 6); fb(2840, 'happy_peak', 8); fb(2900, 'proud_s', 8); fb(2934, 'happy_peak', 6); fb(2980, 'knowing', 8); fb(3030, 'proud_s', 8); fb(3058, 'happy_peak', 8); fb(3090, 'raised_brow', 8)   # ending: his reaction on screen

# ------------------------------------------------------------------ cart: parked; the lap 1840-1985 along LAP (MAIN seated, root follows)
def lap_pos(u):
    n = len(LAP); x = (u % 1.0) * n; i = int(x); t = x - i
    p = LAP[i % n].lerp(LAP[(i + 1) % n], t); d = (LAP[(i + 1) % n] - LAP[i % n]).normalized(); return p, math.atan2(d.y, d.x)
# cart path: the corner-flag start is LAP[0] region; cart parked at CART_P before/after; laps once, stylised speed with ease
LAP_A, LAP_B = 1840, 1985
CART_KEYS = [(1, CART_P, CART_YAW), (LAP_A - 1, CART_P, CART_YAW)]
def ease(t): return t * t * (3 - 2 * t)
for f in range(LAP_A, LAP_B + 1, 2):
    u = ease((f - LAP_A) / (LAP_B - LAP_A))
    p, yaw = lap_pos(u)
    CART_KEYS.append((f, p - V((0, 0, 0.03)), math.degrees(yaw) + 180.0))
CART_KEYS.append((LAP_B + 2, CART_P, CART_YAW + 360.0)); CART_KEYS.append((FEND, CART_P, CART_YAW + 360.0))
prev_yaw = None
for f, p, yaw in CART_KEYS:
    if prev_yaw is not None:
        while yaw - prev_yaw > 180: yaw -= 360
        while yaw - prev_yaw < -180: yaw += 360
    prev_yaw = yaw
    CARTR.location = p; CARTR.rotation_euler = (0, 0, math.radians(yaw))
    CARTR.keyframe_insert('location', frame=f); CARTR.keyframe_insert('rotation_euler', frame=f)
set_interp(CARTR, 'LINEAR')
# the lap jump back to the parked spot at 1987 is hidden: the cart ends the lap at the corner = next to CART_P (LAP[0] ~ corner)
for fc in iter_fcurves(CARTR.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (LAP_B,): k.interpolation = 'CONSTANT'
# trail reveal follows the lap progress
TRAIL = OB['WireTrail']
for f in range(LAP_A, LAP_B + 1, 2):
    TRAIL.data.bevel_factor_end = ease((f - LAP_A) / (LAP_B - LAP_A)); TRAIL.data.keyframe_insert('bevel_factor_end', frame=f)
TRAIL.data.bevel_factor_end = 0.0; TRAIL.data.keyframe_insert('bevel_factor_end', frame=1)
show_ranges(TRAIL, [(LAP_A - 4, 1992)])   # only while it is being laid + the loop closing (a glowing band on the ground near the camera otherwise)
# MAIN root while seated: follow the cart (keys every 2 frames)
def cart_world(f, local):
    sc.frame_set(f); vl.update(); return CARTR.matrix_world @ V(local), math.degrees(CARTR.matrix_world.to_euler().z)
SEAT_KEYS = []   # seated: GROOT is Child Of the cart 1805-2057 (local = SEAT_L, facing the wheel) - no interpolation drift

# ================================================================== root anim (stances + seated follow)
def root_anim():
    keys = {}
    for (f, x, y, z, yaw) in sorted(STANCES): keys[f] = ((x, y, z), yaw, 'C')
    for f, p, yaw in SEAT_KEYS: keys[f] = (tuple(p), yaw, 'L')
    prev = None
    for f in sorted(keys):
        loc, yaw, kind = keys[f]
        if prev is not None:
            while yaw - prev > 180: yaw -= 360
            while yaw - prev < -180: yaw += 360
        prev = yaw
        GROOT.location = loc; GROOT.rotation_euler = (0, 0, math.radians(yaw))
        GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
    lin = {f for f, k in keys.items() if k[2] == 'L'}
    last_seat = max(lin) if lin else -1
    for fc in iter_fcurves(GROOT.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR' if (int(k.co.x) in lin and int(k.co.x) != last_seat) else 'CONSTANT'
# seated hands on the wheel (cart-local targets -> world, keyed every 4 frames)
for f in list(range(1806, 1836, 4)) + list(range(1836, 1990)) + [2046, 2050, 2054]:   # every frame while the cart moves   # seated: both palms rest on the thighs (cart-relative), never hanging into the seat
    cm = CARTR.matrix_world.to_3x3() if sc.frame_set(f) is None else None
    for side, dy in (('R', 0.11), ('L', -0.11)):
        p, _ = cart_world(f, SEAT_L + V((-0.30, dy, 0.60)))
        Mh = handM(side, cm @ V((-1, 0, -0.15)), cm @ V((0, 0, -1)))
        pw, _ = cart_world(f, SEAT_L + V((0.15, dy * 6.0, 0.75)))       # elbow pole: behind and outside, in cart space
        key_ik(IKT, side, f, wrist_for(p, Mh, side), eul(Mh), pw, 1.0)
grip(RIGO, 1806, 'L', 'relaxed'); grip(RIGO, 1806, 'R', 'relaxed')
# (hands-on-wheel IK is refined after the seated test render; until then the arms rest - influence 0)
# fist pump 1990-2040 (right arm up, seated)
hand('R', 1992, Wl(1992, 0.25, -0.22, 1.35) if False else cart_world(1992, SEAT_L + V((-0.30, 0.30, 1.00)))[0], V((0.2, 0, 1)), V((0, 1, 0)), 1.0, 'high')
key_ik(IKT, 'R', 2004, wrist_for(cart_world(2004, SEAT_L + V((-0.32, 0.30, 1.12)))[0], handM('R', V((0.1, 0, 1)), V((0, 1, 0))), 'R'), eul(handM('R', V((0.1, 0, 1)), V((0, 1, 0)))), cart_world(2004, SEAT_L + V((0.1, 0.7, 1.0)))[0], 1.0)
key_ik(IKT, 'R', 2016, wrist_for(cart_world(2016, SEAT_L + V((-0.32, 0.30, 1.02)))[0], handM('R', V((0.1, 0, 1)), V((0, 1, 0))), 'R'), eul(handM('R', V((0.1, 0, 1)), V((0, 1, 0)))), cart_world(2016, SEAT_L + V((0.1, 0.7, 1.0)))[0], 1.0)
key_ik(IKT, 'R', 2028, wrist_for(cart_world(2028, SEAT_L + V((-0.32, 0.30, 1.12)))[0], handM('R', V((0.1, 0, 1)), V((0, 1, 0))), 'R'), eul(handM('R', V((0.1, 0, 1)), V((0, 1, 0)))), cart_world(2028, SEAT_L + V((0.1, 0.7, 1.0)))[0], 1.0)
grip(RIGO, 1990, 'R', 'fist'); grip(RIGO, 2040, 'R', 'fist'); grip(RIGO, 2050, 'R', 'relaxed')

# ================================================================== key body / legs / face / blinks
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: key_pose(RIGO, f, BPOSE[f])
for f in range(1, FEND, 36):                 # breathing / micro drift in long gaps (no frozen holds)
    prev = [g for g in fr_sorted if g <= f]
    if not prev: continue
    nxt = [g for g in fr_sorted if g > f]
    if (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
    br = 1.2 * math.sin(f / 36 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1.4, 1.4), v[2]) for k, v in BPOSE[prev[-1]].items()}
    if not (J_SPACE1 <= f < J_STAD1 or J_SPACE2 <= f < J_STAD2): key_pose(RIGO, f, pz)   # (random draws still made: same sequence as v202)
for f in sorted(SPB): key_pose(RIGO, f, SPB[f])   # v203 space performance
hips = RIGO.pose.bones['mixamorig:Hips']
for f in sorted(LEGS):
    d = LEGS[f]; key_pose(RIGO, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
root_anim()
co_ = GROOT.constraints.new('CHILD_OF'); co_.target = CARTR; co_.inverse_matrix = Matrix.Identity(4)
for f, v in ((1, 0.0), (1804, 0.0), (1805, 1.0), (2057, 1.0), (2058, 0.0)):
    co_.influence = v; co_.keyframe_insert('influence', frame=f)
for fc in iter_fcurves(GROOT.animation_data.action):
    if 'influence' in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def hold_gaps(idb, gap=40, path_filter=None):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if path_filter and not any(p in fc.data_path for p in path_filter): continue
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
hold_gaps(RIGO, 40, ['Hips', 'UpLeg', 'Leg"', 'Foot', 'Hand'])
hold_gaps(RIGO, 40, ['constraints'])
for side in ('R', 'L'):
    for o in IKT[side][:2]: hold_gaps(o, 40)
CH.face_beats(BODY, FACE, FEND)
CH.blinks(BODY, [70, 190, 300, 420, 515, 612, 680, 800, 905, 1030, 1130, 1190, 1305, 1420, 1530, 1650, 1735, 1830, 2090, 2185, 2290, 2390, 2470, 2580, 2700, 2775, 2840, 2960, 3080])

exec(open(os.path.join(HERE, 'film_fx.py')).read())
