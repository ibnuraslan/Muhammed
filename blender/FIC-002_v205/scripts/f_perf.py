# exec'd from film.py after f_setup: every performance + the story props (FIC-002, beat frames from FinalMeal_PLAN.md).
# Coordinates: restaurant MAIN at (0,0) facing +Y (yaw 90; his right = +X); WOMAN-A at (+0.80,0); counter top z 0.78, y 0.30-0.92.
# Home = restaurant + (HX,0,0). Car: MAIN driving (+Y) at (CX+1.17-0.55.., -9.86).
from actor import child_of, follow
from hlib import iter_fcurves
mA, wA, oA, sA = ACTORS['MAIN'], ACTORS['WOMAN'], ACTORS['OLDER'], ACTORS['SECOND']
OBJ = bpy.data.objects
EXTRA = {
    'smirk': {'smile_L': 1.1, 'brows_up': 0.45, 'happy': 0.35, 'smile': 0.3}, 'laugh_big': {'smile': 1.4, 'vis_A': 0.85, 'brows_up': 0.6, 'happy': 0.55}, 'laugh_big2': {'smile': 1.3, 'vis_A': 0.6, 'brows_up': 0.7, 'happy': 0.7, 'vis_E': 0.2}, 'smirk2': {'smile_R': 0.6, 'brows_down': 0.25, 'smile': 0.2},
    'scoff': {'smile_L': 0.5, 'brows_up': 0.6, 'vis_E': 0.25}, 'curious': {'brows_up': 0.55, 'smile': 0.15, 'vis_M': 0.2},
    'puzzled': {'brows_up': 0.35, 'brows_angry': 0.3, 'frown': 0.35, 'vis_M': 0.3},
    'cry': {'sad': 1.15, 'brows_sad': 1.0, 'vis_O': 0.22, 'frown': 0.45}, 'cry2': {'sad': 1.0, 'brows_sad': 1.0, 'vis_E': 0.3, 'frown': 0.55},
    'tremble': {'sad': 0.7, 'brows_sad': 0.8, 'frown': 0.6, 'vis_M': 0.4}, 'freeze': {'smile_L': 0.35, 'eyes_wide': 0.35, 'brows_up': 0.35},
    'yuck': {'frown': 0.8, 'brows_down': 0.6, 'angry': 0.3, 'vis_E': 0.5}, 'chef_cold': {'stubborn': 0.35, 'smile': 0.35, 'brows_down': 0.2},
    'chef_lean': {'stubborn': 0.5, 'smile_L': 0.45, 'brows_down': 0.35, 'brows_up': 0.0},
    'joy': {'smile': 1.1, 'brows_up': 0.75, 'vis_A': 0.35, 'eyes_wide': 0.2}, 'startle': {'eyes_wide': 0.6, 'brows_up': 0.6, 'vis_O': 0.55, 'surprised': 0.6},
    'dread': {'eyes_wide': 0.6, 'brows_sad': 0.7, 'brows_up': 0.4, 'vis_M': 0.3}, 'dread2': {'eyes_wide': 0.65, 'brows_sad': 0.9, 'frown': 0.5, 'vis_E': 0.25},
    'refuse': {'frown': 0.6, 'brows_sad': 0.5, 'eyes_wide': 0.3, 'vis_E': 0.3}, 'hurt': {'sad': 0.8, 'brows_sad': 0.85, 'frown': 0.3, 'vis_M': 0.45},
    'hurt2': {'sad': 0.95, 'brows_sad': 0.7, 'frown': 0.5}, 'squeeze': {'brows_down': 0.9, 'wince': 0, 'vis_M': 0.6, 'frown': 0.3},
    'chew_a': {'brows_down': 0.7, 'vis_M': 0.7, 'frown': 0.2}, 'chew_b': {'brows_down': 0.75, 'vis_E': 0.2, 'frown': 0.25},
    'peek': {'brows_up': 0.3, 'brows_sad': 0.3, 'vis_M': 0.3}, 'relief2': {'happy': 0.8, 'brows_up': 0.5, 'vis_O': 0.15},
    'content': {'smile': 0.55, 'brows_up': 0.2}, 'hum': {'smile': 0.35, 'vis_M': 0.3, 'brows_up': 0.15},
    'alarm': {'eyes_wide': 0.65, 'brows_up': 0.6, 'vis_O': 0.65, 'surprised': 0.8}, 'officer': {'stubborn': 0.35, 'brows_down': 0.35},
    'officer2': {'brows_down': 0.55, 'frown': 0.25, 'vis_M': 0.2},
}
for k, d in EXTRA.items(): d.pop('wince', None)
CH.EXPR.update(EXTRA)
V = Vector
def yawd(a): return Matrix.Rotation(math.radians(a), 3, 'Z')

# ------------------------------------------------------------------ prop helpers
def mk_plate(name, r=0.14, mat=None):
    return lathe(name, [(0.0, 0.0), (r * 0.62, 0.0), (r * 0.7, 0.006), (r * 0.72, 0.012), (r * 0.95, 0.02), (r, 0.024), (r * 0.97, 0.026),
                        (r * 0.9, 0.022), (r * 0.7, 0.016), (0.0, 0.016)], mat or M['white'], C_P)
def mk_cloche(name, r=0.155, h=0.205):
    prof = [(r * math.cos(t * math.pi / 2) * (1.0 if t > 0 else 1.0), h * math.sin(t * math.pi / 2)) for t in [i / 16 for i in range(17)]]
    prof = [(r + 0.01, 0.0), (r, 0.004)] + prof[1:]
    o = lathe(name, prof, M['silver'], C_P)
    for p_ in o.data.polygons: p_.use_smooth = True
    sol = o.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.004
    k = lathe(name + '_Knob', [(0.0, 0.0), (0.012, 0.0), (0.008, 0.012), (0.018, 0.022), (0.019, 0.03), (0.0, 0.034)], M['silver'], C_P)
    k.parent = o; k.location = (0, 0, h)
    return o

def two_sided(name, front, back, rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t1 = N.new('ShaderNodeTexImage'); t1.image = bpy.data.images.load(front, check_existing=True)
    t2 = N.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(back, check_existing=True)
    g = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(g.outputs['Backfacing'], mx.inputs['Factor']); L.new(t1.outputs['Color'], mx.inputs[6]); L.new(t2.outputs['Color'], mx.inputs[7])
    L.new(mx.outputs[2], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    return m

def key_tf(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3; o.keyframe_insert('scale', frame=f)

def bone_w(rig, bone, f):
    sc.frame_set(f); vl.update(); return rig.matrix_world @ rig.pose.bones['mixamorig:' + bone].matrix

def attach(o, rig, bone, local_m):
    """Child Of a bone with identity inverse: world = bone @ local (no gap; local designed in bone space)."""
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = 'mixamorig:' + bone
    c.inverse_matrix = Matrix.Identity(4); o.matrix_basis = local_m; return c

def consts(idb):
    if idb.animation_data and idb.animation_data.action:
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ================================================================== MAIN (restaurant f1-1366, home 1367-2582, car 2583-2897)
m = mA
m.stance(1, 0.0, 0.0, 0.0, 90)
m.stance(1367, HX, 0.0, 0.0, 90)
m.stance(1925, HX, -0.10, 0.0, 90)                # B10 the chair scrapes back 10 cm
m.stance(2583, CX + 1.17, -9.86, 0.0, 90)        # B16 driving
m.stance(2900, CX + 1.17, -60.0, -30.0, 90)      # gone (the wreck is LATER, the driver seat is empty)
m.legs(1, 'sit'); m.legs(2583, 'sit')
m.LG[2583] = {'LeftUpLeg': (70, 0, -3), 'RightUpLeg': (70, 0, 3), 'LeftLeg': (-58, 0, 0), 'RightLeg': (-55, 0, 0), 'LeftFoot': (12, 0, 0), 'RightFoot': (12, 0, 0), '_d': 0.40}
TZ = TOPZ + 0.012
def rest_table(a, side, f, fwd=0.36, lat=0.17, z=TZ + 0.022):
    sg = 1 if side == 'L' else -1
    a.handL(side, f, (fwd, sg * lat, z), (0.9, -sg * 0.25, -0.12), (0, 0, -1), 1.0, 'low'); a.grip(f, side, 'relaxed')
def lap(a, side, f):
    sg = 1 if side == 'L' else -1
    a.handL(side, f, (0.30, sg * 0.12, 0.60), (0.8, -sg * 0.35, -0.2), (0, 0, -1), 1.0, 'low'); a.grip(f, side, 'relaxed')
# --- B1 (1-157): the blank menu. Left hand flat on the left page, right fingertips lift the cover's free edge (keys every 2 f)
MENU_Y0, MENU_Y1 = 0.36, 0.66
SPX = -0.12        # spine line x (his left of centre); the cover opens from +X over to -X
def cover_theta(f):
    if f <= 1: return 15.0
    if f <= 62: return 15 + (62 - 15) * ((f - 1) / 61.0) ** 1.1
    if f <= 100: t = (f - 62) / 38.0; return 62 + 116 * (t * t * (3 - 2 * t))
    return 178.0
body_keys = [(1, 18, 26, 4, 0), (40, 20, 30, -3, 2), (70, 18, 22, 6, -3), (110, 14, 18, -6, 0), (157, 8, 10, 0, 0)]
for f, le, pi, ya, ti in body_keys: m.body(f, le, pi, ya, ti)
for f in list(range(1, 63, 2)) + [62]:
    th = math.radians(cover_theta(f)); ez = TZ + 0.012
    edge = V((SPX + 0.24 * math.cos(th), 0.51, ez + 0.24 * math.sin(th)))
    n = V((math.sin(th), 0, -math.cos(th)))                 # outward normal of the cover's inner face
    to_sp = V((-math.cos(th), 0, -math.sin(th)))
    pc = edge - to_sp * 0.035 + n * 0.028
    m.hand('R', f, pc, V((0.15, 1.0, 0.0)), -n, 1.0, 'low')
m.grip(1, 'R', 'cup'); m.grip(62, 'R', 'cup')
rest_table(m, 'R', 90, 0.34, 0.20)
for f in (1, 60, 120): m.hand('L', f, V((-0.25, 0.47 + (f - 60) * 0.0002, TZ + 0.026)), V((0.2, 1.0, -0.1)), V((0, 0, -1)), 1.0, 'low')
m.grip(1, 'L', 'flat')
m.fb(1, 'curious', 4); m.fb(40, 'puzzled', 8); m.fb(70, 'frown_s', 6); m.fb(95, 'confused', 8); m.fb(115, 'puzzled', 6); m.fb(140, 'curious', 8)
# --- B2 (158-559): he settles on the seat (sit-down shift), looks to the chef, the dish arrives
for f, le, pi, ya, ti in ((158, 6, 6, 0, 0), (175, 2, -4, 0, 3), (195, 10, 8, 0, -2), (220, 6, 2, -18, 0), (260, 4, 0, -32, 2), (300, 5, 2, -40, 0),
                          (340, 6, 4, -20, -2), (380, 8, 6, 15, 0), (420, 10, 10, 25, 3), (460, 8, 8, 0, 0), (500, 6, 2, -10, 0), (540, 6, 0, 0, 2)):
    m.body(f, le, pi, ya, ti)
rest_table(m, 'R', 158, 0.34, 0.20); rest_table(m, 'L', 158, 0.34, 0.20)
rest_table(m, 'L', 540, 0.33, 0.19); rest_table(m, 'R', 540, 0.33, 0.21)
m.fb(158, 'neutral', 8); m.fb(200, 'curious', 8); m.fb(260, 'puzzled', 8); m.fb(320, 'curious', 8); m.fb(380, 'halfsmile', 8)
m.fb(430, 'knowing', 8); m.fb(480, 'curious', 8); m.fb(520, 'puzzled', 6)
# --- B3 (560-983): "scam": smirk, eye roll, right open palm to the camera; freezes as she cries
for f, le, pi, ya, ti in ((560, 4, 0, 0, 0), (590, 0, -10, 10, 4), (620, -4, -14, 22, 6), (660, -2, -8, 30, 4), (700, 2, -4, 10, 0),
                          (740, 2, 4, 20, 0), (790, 2, 6, 26, 2), (840, 3, 8, 30, 0), (900, 3, 10, 28, -2), (960, 2, 8, 20, 0)):
    m.body(f, le, pi, ya, ti)
m.handL('R', 600, (0.38, -0.22, 0.95), (0.6, -0.2, 0.75), (0.75, 0.1, 0.2), 1.0, 'low'); m.grip(600, 'R', 'flat')
m.handL('R', 680, (0.40, -0.24, 0.97), (0.55, -0.25, 0.8), (0.8, 0.05, 0.15), 1.0, 'low')
rest_table(m, 'R', 730, 0.33, 0.21)
m.fb(560, 'smirk', 8); m.fb(590, 'scoff', 6); m.fb(625, 'smirk2', 8); m.fb(660, 'smirk', 8); m.fb(705, 'knowing', 8); m.fb(760, 'smirk', 8)
m.fb(820, 'curious', 8); m.fb(870, 'freeze', 6); m.fb(905, 'eyeswide', 8); m.fb(945, 'worried' if 'worried' in CH.EXPR else 'nervous', 8)
# --- B4-B6 (984-1322): the cake; laugh + right palm slaps the counter (1180); right index pushes the plate away (1245-1290)
for f, le, pi, ya, ti in ((984, 6, 6, 0, 0), (1020, 4, 10, 0, 0), (1080, 2, 12, 4, 0), (1140, 4, 10, 0, 0), (1164, -6, -20, 0, 4),
                          (1176, 2, -6, 0, -3), (1186, -8, -24, 0, 5), (1198, 0, -8, 0, -3), (1212, -4, -14, 0, 3), (1232, 8, 10, 0, 0),
                          (1260, 10, 14, -8, 0), (1300, 6, 6, -14, -3)):
    m.body(f, le, pi, ya, ti)
rest_table(m, 'R', 984, 0.33, 0.21)
m.handL('R', 1168, (0.36, -0.22, TZ + 0.14), (0.9, 0.15, -0.3), (0, 0, -1), 1.0, 'low'); m.grip(1168, 'R', 'flat')
m.handL('R', 1180, (0.37, -0.22, TZ + 0.016), (0.9, 0.15, -0.05), (0, 0, -1), 1.0, 'low')
m.handL('R', 1196, (0.37, -0.22, TZ + 0.016), (0.9, 0.15, -0.05), (0, 0, -1), 1.0, 'low')
m.handL('R', 1212, (0.34, -0.21, TZ + 0.06), (0.9, 0.1, -0.2), (0, 0, -1), 1.0, 'low')
PLATE_M0 = V((0.03, 0.58, TOPZ))
def push_hand(f, px, py):
    # fingertip of the index on the plate rim (the side nearest him); palm down, index pointing at the plate
    rim = V((px, py - 0.14, TZ + 0.02))
    m.hand('R', f, rim + V((0.03, -0.085, 0.03)), V((-0.2, 1.0, -0.25)), V((0, 0, -1)), 1.0, 'low')
push_hand(1236, PLATE_M0.x, PLATE_M0.y); m.grip(1234, 'R', 'point')
push_hand(1248, PLATE_M0.x, PLATE_M0.y)
push_hand(1286, PLATE_M0.x, PLATE_M0.y + 0.13); m.grip(1290, 'R', 'point')
rest_table(m, 'R', 1306, 0.33, 0.21)
m.fb(984, 'curious', 6); m.fb(1010, 'puzzled', 6); m.fb(1060, 'confused', 8); m.fb(1100, 'smirk', 8); m.fb(1160, 'laugh_big', 4)
m.fb(1185, 'laugh_big2', 4); m.fb(1200, 'laugh_big', 4); m.fb(1220, 'grin', 8); m.fb(1240, 'yuck', 6); m.fb(1270, 'disgust' if 'disgust' in CH.EXPR else 'yuck', 6)
m.fb(1300, 'smirk', 8)
# --- B7 (1323-1435): orbit; he leans back and settles; set swap at 1367 (same pose relative to the seat)
for f, le, pi, ya, ti in ((1323, 4, 2, -8, 0), (1350, 2, 0, 0, 0), (1367, 2, 0, 0, 0), (1400, 4, 4, 6, 2), (1435, 5, 6, 0, 0)):
    m.body(f, le, pi, ya, ti)
lap(m, 'R', 1330); lap(m, 'L', 1330)
m.fb(1323, 'content', 10); m.fb(1380, 'calm', 10); m.fb(1420, 'hum', 10)
# --- B8 (1436-1703): dark room; lights on (1462): startle (1470) then a big laugh (1560); hands up in surprise (apart)
for f, le, pi, ya, ti in ((1436, 4, 6, 0, 0), (1462, 2, 4, 20, 0), (1470, -10, -12, 30, 4), (1490, -6, -6, 36, 2), (1520, 0, 0, 22, -3),
                          (1560, -6, -14, 10, 4), (1580, 2, -4, 0, -2), (1600, -4, -10, 15, 3), (1640, 4, 2, 30, 0), (1680, 6, 4, 38, 0)):
    m.body(f, le, pi, ya, ti)
lap(m, 'R', 1466); lap(m, 'L', 1466)
for side, sg in (('R', -1), ('L', 1)):
    m.handL(side, 1474, (0.30, sg * 0.24, 1.02), (0.1, sg * 0.25, 1), (0.8, 0, 0.1), 1.0, 'low'); m.grip(1474, side, 'flat')
    m.handL(side, 1500, (0.30, sg * 0.25, 1.00), (0.1, sg * 0.25, 1), (0.8, 0, 0.1), 1.0, 'low')
    rest_table(m, side, 1530, 0.34, 0.20)
m.fb(1436, 'calm', 8); m.fb(1462, 'startle', 4); m.fb(1480, 'alarm', 6); m.fb(1505, 'joy', 6); m.fb(1530, 'laugh_big2', 6); m.fb(1560, 'laugh_big', 6)
m.fb(1600, 'joy', 8); m.fb(1640, 'grin', 8); m.fb(1680, 'warm', 8)
rest_table(m, 'R', 1700, 0.30, 0.26); rest_table(m, 'L', 1700, 0.30, 0.26)
# --- B9-B10 (1704-2018): she brings the cake; the smile drains, panic; chair scrapes back (1925)
for f, le, pi, ya, ti in ((1704, 6, 4, 38, 0), (1740, 4, 6, 30, 0), (1770, 4, 14, 10, 0), (1800, 6, 22, 0, 0), (1830, 6, 24, 0, 0),
                          (1861, 12, 18, 0, 0), (1880, 6, 10, 0, 0), (1900, 2, 4, 0, -3), (1925, -6, -2, 0, 0), (1950, -4, 2, 4, 3), (1975, -2, 0, -4, 0), (2000, -4, -2, 0, 2)):
    m.body(f, le, pi, ya, ti)
m.fb(1704, 'grin', 8); m.fb(1745, 'joy', 8); m.fb(1775, 'curious', 6); m.fb(1800, 'puzzled', 6); m.fb(1830, 'freeze', 6)
m.fb(1861, 'dread', 6); m.fb(1880, 'eyeswide', 6); m.fb(1900, 'panic', 6); m.fb(1925, 'horror', 6); m.fb(1950, 'panic2', 6); m.fb(1975, 'dread2', 6); m.fb(2000, 'panic', 6)
# --- B11 (2019-2153): palms up, head shakes, leans back (hands apart, never across the fork)
for f, le, pi, ya, ti in ((2019, -4, 0, 0, 0), (2035, -8, -4, -14, 0), (2050, -10, -4, 14, 0), (2065, -10, -6, -14, 0), (2080, -10, -4, 12, 0),
                          (2100, -8, -2, -6, 0), (2130, -6, 0, 0, 2), (2153, -4, 2, 0, 0)):
    m.body(f, le, pi, ya, ti)
for side, sg in (('R', -1), ('L', 1)):
    m.handL(side, 2028, (0.30, sg * 0.24, 0.98), (0.2, sg * 0.15, 1), (0.9, 0, 0.0), 1.0, 'low'); m.grip(2028, side, 'flat')
    m.handL(side, 2120, (0.30, sg * 0.25, 0.97), (0.2, sg * 0.15, 1), (0.9, 0, 0.0), 1.0, 'low')
    rest_table(m, side, 2150, 0.30, 0.26)
m.fb(2019, 'refuse', 6); m.fb(2040, 'panic', 6); m.fb(2062, 'refuse', 6); m.fb(2085, 'nervous', 6); m.fb(2110, 'refuse', 6); m.fb(2140, 'nervous2', 8)
# --- B12-B13 (2154-2334): they laugh; he squirms (nervous smile), sees her hurt
for f, le, pi, ya, ti in ((2154, -2, 2, 20, 0), (2190, 0, 4, 28, 3), (2222, 2, 6, 32, 0), (2270, 4, 8, 26, -2), (2311, 6, 10, 10, 0), (2334, 8, 14, 0, 0)):
    m.body(f, le, pi, ya, ti)
m.fb(2154, 'nervous', 6); m.fb(2190, 'nervous2', 8); m.fb(2230, 'worried' if 'worried' in CH.EXPR else 'sad_s', 8); m.fb(2280, 'sigh', 8); m.fb(2320, 'determined', 8)
# --- B14 (2335-2492): picks the fork up off the plate (2350), crumb bite (stops at the lips), chews eyes shut
for f, le, pi, ya, ti in ((2335, 12, 18, 0, 0), (2350, 16, 26, 0, 0), (2380, 14, 18, 0, 0), (2410, 6, 2, 0, 0), (2425, 4, -2, 0, 0),
                          (2445, 6, 2, 0, 2), (2465, 6, 0, 0, -2), (2492, 6, 4, 0, 0)):
    m.body(f, le, pi, ya, ti)
lap(m, 'L', 2335)
FORK_ON_PLATE = None   # set in the props section
m.fb(2335, 'determined', 6); m.fb(2360, 'dread', 8); m.fb(2395, 'squeeze', 6); m.fb(2425, 'chew_a', 4); m.fb(2440, 'chew_b', 4)
m.fb(2455, 'chew_a', 4); m.fb(2470, 'chew_b', 4)
# --- B15-B16 (2493-2673): one eye opens, exhale, relieved smile; drives home relaxed
for f, le, pi, ya, ti in ((2493, 6, 4, 0, 0), (2510, 4, 0, 8, 0), (2525, 2, -6, -6, 2), (2545, 0, -4, 0, 0), (2582, 2, 0, 0, 0)):
    m.body(f, le, pi, ya, ti)
m.fb(2493, 'peek', 6); m.fb(2510, 'relief', 6); m.fb(2530, 'relief2', 6); m.fb(2560, 'content', 8)
# --- car (2583-2899): hands on the wheel (rim points found in props), relaxed, taps; turns at 2820; airbag
for f, le, pi, ya, ti in ((2583, 6, 4, 0, 0), (2620, 6, 2, 6, 0), (2660, 6, 4, -4, 2), (2690, 8, 6, 0, 0), (2720, 6, 2, -6, 0), (2760, 6, 2, 4, -2),
                          (2800, 6, 4, 0, 0), (2820, 4, 2, 55, 0), (2832, 2, 0, 70, 2), (2840, -4, 2, 60, -6), (2899, -4, 2, 60, -6)):
    m.body(f, le, pi, ya, ti)
m.fb(2583, 'content', 8); m.fb(2620, 'hum', 8); m.fb(2680, 'calm', 8); m.fb(2720, 'hum', 8); m.fb(2780, 'content', 8); m.fb(2818, 'curious', 4)
m.fb(2828, 'alarm', 4); m.fb(2840, 'horror', 2)
m.blink(60, 150, 290, 410, 520, 640, 730, 905, 1030, 1120, 1250, 1340, 1440, 1590, 1690, 1790, 1880, 1990, 2100, 2200, 2300, 2510, 2600, 2700, 2770)

# ================================================================== WOMAN: soup woman (A) f1-1366 at (0.8,0); daughter (B) from 1367 at home
w = wA
w.stance(1, 0.80, 0.0, 0.0, 90)
w.stance(1367, HX + 1.95, 2.18, 0.0, 90)          # B: by the switch in the dark (faces the wall/switch +Y)
w.legs(1, 'sit'); w.legs(1367, 'stand')
for f, le, pi, ya, ti in ((1, 10, 14, -10, 0), (60, 8, 10, -20, 2), (120, 6, 6, 4, 0), (200, 8, 8, -6, -2), (300, 6, 4, -24, 0), (380, 6, 6, -14, 2),
                          (430, 10, 12, 0, 0), (560, 8, 6, -10, 0), (640, 6, 4, -24, 3), (700, 6, 6, -8, 0), (760, 12, 14, 0, 0), (800, 16, 24, 0, 0),
                          (840, 14, 22, 0, 2), (870, 6, 10, 0, 6), (900, 8, 16, 0, -4), (930, 10, 18, 0, 5), (960, 12, 20, -4, -3), (1000, 12, 20, -6, 2), (1366, 10, 16, 0, 0)):
    w.body(f, le, pi, ya, ti)
rest_table(w, 'R', 1, 0.33, 0.18); rest_table(w, 'L', 1, 0.33, 0.18)
# hand rises and hovers in front of her mouth (>= 6 cm away), 880-1000
w.handL('L', 870, (0.32, 0.17, TZ + 0.012), (0.9, -0.25, -0.12), (0, 0, -1), 1.0, 'low')
w.handL('L', 900, (0.25, 0.06, 1.12), (0.2, -0.45, 0.9), (0.75, -0.3, 0.0), 1.0, 'low'); w.grip(900, 'L', 'relaxed')
w.handL('L', 1000, (0.26, 0.06, 1.13), (0.2, -0.45, 0.9), (0.75, -0.3, 0.0), 1.0, 'low')
rest_table(w, 'L', 1040, 0.33, 0.18)
w.fb(1, 'curious', 6); w.fb(80, 'calm', 8); w.fb(160, 'halfsmile', 8); w.fb(300, 'curious', 8); w.fb(430, 'warm', 8); w.fb(560, 'halfsmile', 8)
w.fb(700, 'curious', 8); w.fb(790, 'eyeswide', 6); w.fb(830, 'tremble', 6); w.fb(860, 'cry', 6); w.fb(890, 'cry2', 6); w.fb(920, 'cry', 6); w.fb(950, 'cry2', 6); w.fb(990, 'cry', 8)
w.blink(90, 230, 380, 520, 680, 800, 880, 940)
# B (daughter): switch (1460: right index on the rocker), arms out in surprise (hands at shoulder height), walks out (1600-1650);
# enters with the cake (1704), sets it down from his right side (1770), offers the fork (2025), laughs, hurt, lays the fork (2290)
w.body(1367, 0, 0, 0, 0)
SWP = V((HX + 1.95, 2.528 - 0.012, 1.25))
w.hand('R', 1440, SWP + V((0.03, -0.10, -0.04)), V((0.1, 1, 0.3)), V((0, 0.3, -1)), 1.0, 'low'); w.grip(1440, 'R', 'point')
w.hand('R', 1456, SWP + V((0.02, -0.075, -0.02)), V((0.1, 1, 0.2)), V((0, 0.3, -1)), 1.0, 'low')
w.hand('R', 1462, SWP + V((0.02, -0.075, -0.035)), V((0.1, 1, 0.2)), V((0, 0.3, -1)), 1.0, 'low')
w.stance(1470, HX + 1.75, 1.95, 0.0, -115)        # turns to the room (a pivot hidden by her switch-side framing)
for side, sg in (('R', -1), ('L', 1)):
    w.handL(side, 1478, (0.22, sg * 0.30, 1.22), (0.15, sg * 0.4, 1), (0.9, 0, 0.0), 1.0, 'low'); w.grip(1478, side, 'flat')
    w.handL(side, 1540, (0.22, sg * 0.32, 1.24), (0.15, sg * 0.4, 1), (0.9, 0, 0.0), 1.0, 'low')
    w.rest(side, 1570)
w.body(1478, -4, -6, 0, 0); w.body(1520, -2, -4, 10, 3); w.body(1560, 0, 0, -10, 0)
w.stance(1600, HX + 1.75, 1.95, 0.0, 60); w.walk(1600, 1660, (HX + 1.75, 1.95), (HX + 3.4, 2.4))     # exits toward the door (off-camera)
w.legs(1600, 'stand'); w.walk_cycle(1600, 1660)
w.legs(1662, 'stand')
# enters carrying the cake (both hands under the plate rim, pinch on the near rim), walks around the table end to his right side
w.stance(1700, HX + 2.2, 1.5, 0.0, -125); w.walk(1700, 1745, (HX + 2.2, 1.5), (HX + 0.62, 0.42))
w.walk_cycle(1700, 1745); w.legs(1746, 'stand')
w.stance(1746, HX + 0.62, 0.42, 0.0, 180)        # faces -X toward him / the table centre
PLATE_H = V((HX + 0.03, 0.58, TOPZ))          # where the cake lands (the B4 composition, relative to his seat)
w.fb(1367, 'neutral', 8); w.fb(1462, 'joy', 6); w.fb(1490, 'happy_peak', 6); w.fb(1530, 'laugh', 6); w.fb(1570, 'joy', 8)
w.fb(1704, 'warm', 8); w.fb(1746, 'proud_s', 8); w.fb(1790, 'joy', 8); w.fb(1861, 'curious', 8); w.fb(1925, 'confused', 8)
w.fb(2019, 'halfsmile', 8); w.fb(2060, 'grin', 8); w.fb(2154, 'laugh', 4); w.fb(2175, 'happy_peak', 4); w.fb(2198, 'grin', 8)
w.fb(2222, 'hurt', 8); w.fb(2255, 'hurt2', 8); w.fb(2290, 'sad_s', 8); w.fb(2400, 'hopeful', 8); w.fb(2500, 'halfsmile', 8); w.fb(2530, 'warm', 8)
w.blink(1500, 1640, 1760, 1880, 1990, 2120, 2240, 2330, 2440, 2540)
for f, le, pi, ya, ti in ((1700, 4, 10, 0, 0), (1746, 10, 18, 0, 0), (1770, 18, 26, 0, 0), (1800, 6, 10, 0, 0), (1861, 6, 8, 8, 0),
                          (2019, 10, 10, 0, 0), (2154, -4, -10, 0, 4), (2175, 0, -4, 0, -3), (2198, -2, -6, 0, 2), (2222, 6, 14, 0, 0),
                          (2260, 8, 22, 0, -4), (2290, 14, 26, 0, 0), (2320, 8, 16, 0, 0), (2400, 6, 10, 0, 0), (2530, 4, 6, 6, 0)):
    w.body(f, le, pi, ya, ti)

# ================================================================== OLDER: the chef (restaurant only)
o = oA
o.stance(1, -2.6, 1.10, 0.0, 0)                  # in the pass doorway side (off-camera), faces +X
o.legs(1, 'stand')
o.walk(205, 335, (-2.6, 1.10), (0.40, 1.10)); o.walk_cycle(205, 335)
o.legs(337, 'stand')
o.stance(345, 0.40, 1.10, 0.0, -90)              # turns to the diners
CL = {'W': V((0.76, 0.60, TOPZ)), 'M': PLATE_M0}
def carry_pts(f, side):
    """palm centre for carrying (local): plates held out front at chest height"""
    sg = -1 if side == 'R' else 1
    return (0.34, sg * 0.30, 1.08)
# carrying (205-345): both hands pinch the near rim of a plate; plates baked from the hands later (follow)
for side in ('R', 'L'):
    sg = -1 if side == 'R' else 1
    for f in (200, 270, 335):
        o.handL(side, f, carry_pts(f, side), (0.25, sg * 0.05, -0.15), (0.0, -sg * 1.0, 0.2), 1.0, 'low')
    o.grip(200, side, 'pinch')
# set down (345-410): lean, arms forward + out so the plates land at CL (from his root at (0.40,1.10) facing -Y)
o.body(200, 2, 2, 0, 0); o.body(345, 4, 6, 0, 0); o.body(380, 22, 18, 0, 0); o.body(410, 24, 20, 0, 0); o.body(440, 10, 8, 0, 0)
o.body(480, 8, 6, 15, 0); o.body(520, 14, 4, -8, 0); o.body(545, 15, 2, -4, 0); o.body(600, 6, 4, 0, 0)
def rim_palm(plate_c, side, lift=0.0):
    """palm centre on the near (his) rim of a plate, pinching; plate centre world"""
    toward = V((0, 1, 0))                     # the chef stands at +Y
    sgn = 1 if side == 'L' else -1
    side_v = V((1, 0, 0)) * (1 if side == 'L' else -1)
    return plate_c + toward * (0.205 if side == 'L' else 0.215) + side_v * 0.06 + V((0, 0, 0.045 + lift))
for side, key in (('L', 'W'), ('R', 'M')):
    pc = CL[key]
    o.hand(side, 395, rim_palm(pc, side, 0.05), V((0.0, -1, -0.25)), V((0, 0, -1)) if False else V((-0.2 if side == 'L' else 0.2, 0, -1)), 1.0, 'low')
    o.hand(side, 410, rim_palm(pc, side, 0.0), V((0.0, -1, -0.25)), V((-0.2 if side == 'L' else 0.2, 0, -1)), 1.0, 'low')
    o.grip(410, side, 'pinch'); o.grip(418, side, 'relaxed')
    o.hand(side, 430, rim_palm(pc, side, 0.12) + V((0, 0.12, 0)), V((0.0, -1, -0.4)), V((-0.2 if side == 'L' else 0.2, 0, -1)), 1.0, 'low')
    sgo = 1 if side == 'L' else -1
    o.handL(side, 470, (0.26, sgo * 0.28, TZ + 0.025), (0.9, -sgo * 0.2, -0.1), (0, 0, -1), 1.0, 'low'); o.grip(470, side, 'relaxed')
    o.handL(side, 700, (0.26, sgo * 0.28, TZ + 0.025), (0.9, -sgo * 0.2, -0.1), (0, 0, -1), 1.0, 'low')
# carrying hands must sit at the rim positions too: re-key the carry frames so the rim->plate offset is constant
CARRY_REL = {}
# lift the WOMAN's cloche with the left hand (pinch on the knob) 750-830, set it down on the counter behind (0.95,0.86)
KNOB = lambda c: c + V((0, 0, 0.205 + 0.03))
CLO_W_DOWN = V((0.62, 0.84, TOPZ)); CLO_M_DOWN = V((-0.50, 0.80, TOPZ))
def knob_hand(side, f, kpos):
    o.hand(side, f, kpos + V((0, 0, 0.045)), V((0.0, -0.4, -1)), V((0, 0, -1)), 1.0, 'low')
knob_hand('L', 740, KNOB(CL['W']) + V((0, 0.05, 0.10))); o.grip(740, 'L', 'relaxed')
knob_hand('L', 755, KNOB(CL['W'])); o.grip(755, 'L', 'pinch')
knob_hand('L', 790, KNOB(CL['W']) + V((-0.04, 0.12, 0.22)))
knob_hand('L', 830, KNOB(CLO_W_DOWN)); o.grip(830, 'L', 'pinch'); o.grip(838, 'L', 'relaxed')
knob_hand('L', 850, KNOB(CLO_W_DOWN) + V((0, 0.05, 0.12))); o.handL('L', 880, (0.26, 0.28, TZ + 0.025), (0.9, -0.2, -0.1), (0, 0, -1), 1.0, 'low'); o.grip(880, 'L', 'relaxed')
knob_hand('R', 975, KNOB(CL['M']) + V((0, 0.05, 0.10))); o.grip(975, 'R', 'relaxed')
knob_hand('R', 988, KNOB(CL['M'])); o.grip(988, 'R', 'pinch')
knob_hand('R', 1025, KNOB(CL['M']) + V((-0.10, 0.12, 0.28)))
knob_hand('R', 1070, KNOB(CLO_M_DOWN)); o.grip(1070, 'R', 'pinch'); o.grip(1078, 'R', 'relaxed')
knob_hand('R', 1090, KNOB(CLO_M_DOWN) + V((0, 0.05, 0.12))); o.handL('R', 1120, (0.26, -0.28, TZ + 0.025), (0.9, 0.2, -0.1), (0, 0, -1), 1.0, 'low'); o.grip(1120, 'R', 'relaxed')
o.body(740, 14, 16, 8, 0); o.body(790, 10, 10, 10, 0); o.body(830, 14, 14, 18, 0); o.body(880, 6, 6, 0, 0)
o.body(975, 14, 18, -8, 0); o.body(1025, 8, 8, -8, 0); o.body(1070, 12, 12, -20, 0); o.body(1120, 4, 4, 0, 0); o.body(1200, 4, 8, 10, 0); o.body(1300, 4, 6, -6, 0)
o.fb(1, 'chef_cold', 8); o.fb(345, 'chef_cold', 8); o.fb(420, 'cold_smile', 8); o.fb(500, 'chef_lean', 8); o.fb(530, 'chef_lean', 4)
o.fb(600, 'cold', 8); o.fb(760, 'chef_cold', 8); o.fb(900, 'cold_lid', 8); o.fb(990, 'cold_smile', 8); o.fb(1180, 'chef_cold', 8)
o.blink(380, 470, 610, 700, 860, 950, 1100, 1240)

# ================================================================== SECOND: party guest (home) then the police officer (wreck)
s = sA
s.stance(1, HX - 1.6, 1.9, 0.0, -60)              # in the dark corner behind the table
s.stance(1705, HX - 0.80, 1.50, 0.0, -75)          # steps up to the table end for the cake (off-camera during B9)
s.legs(1, 'stand')
s.body(1, 2, 4, 0, 0)
# popper (1488-1495): right hand holds the popper up (below shoulder height), left hand pulls the string down
s.handL('R', 1440, (0.30, -0.22, 1.20), (0.5, 0.2, 0.85), (0, 0.9, 0.2), 1.0, 'low'); s.grip(1440, 'R', 'fist')
s.handL('L', 1440, (0.28, -0.12, 1.08), (0.4, -0.3, -0.8), (0, -0.8, -0.2), 1.0, 'low'); s.grip(1440, 'L', 'pinch')
s.handL('L', 1488, (0.28, -0.12, 1.06), (0.4, -0.3, -0.8), (0, -0.8, -0.2), 1.0, 'low')
s.handL('L', 1494, (0.30, -0.06, 0.88), (0.3, -0.3, -0.9), (0, -0.8, -0.2), 1.0, 'low')
s.handL('R', 1500, (0.32, -0.22, 1.22), (0.5, 0.2, 0.85), (0, 0.9, 0.2), 1.0, 'low')
s.rest('L', 1530); s.rest('R', 1560)
for f, le, pi, ya, ti in ((1440, 4, 2, 0, 0), (1494, -4, -10, 0, 3), (1520, 0, -6, 10, -2), (1560, 2, 0, 25, 0), (2154, -4, -12, 30, 4),
                          (2170, 2, -4, 30, -3), (2186, -4, -10, 30, 3), (2222, 2, 4, 20, 0)):
    s.body(f, le, pi, ya, ti)
s.fb(1, 'neutral', 8); s.fb(1440, 'grin', 8); s.fb(1494, 'happy_peak', 4); s.fb(1530, 'laugh', 6); s.fb(1600, 'grin', 8)
s.fb(2154, 'laugh', 4); s.fb(2172, 'happy_peak', 4); s.fb(2190, 'laugh', 4); s.fb(2222, 'grin', 8)
s.blink(1520, 1660, 1800, 1950, 2100, 2240)
# officer (v204, director audit): searches the wreck from the PASSENGER side with his torch; turns to the passenger window off
# screen (the cut to the receipt at 3033), his gloved left hand picks the receipt up (3205), he steps back, turns out and reads it
OFF_W = (CX + 2.96, -9.66)          # at the passenger window, facing -X (into the car)
s.stance(2898, CX + 3.30, -11.70, 0.0, 90); s.walk(2930, 3000, (CX + 3.30, -11.70), (CX + 3.20, -10.15)); s.walk_cycle(2930, 3000)
s.legs(2898, 'stand'); s.legs(3002, 'stand')
# (insert 3036-3235 is a tight top-down on the receipt: his root is placed so his left arm can reach it through the window;
#  only the gloved hand and forearm enter frame; the pose is never seen whole, and the cut at 3236 puts him back on the road)
INS_ROOT = (CX + 1.93 + 0.48, -9.62 + 0.21, 0.41 + 0.40 - 1.39)
s.stance(3033, INS_ROOT[0], INS_ROOT[1], INS_ROOT[2], 180)
s.stance(3236, CX + 3.22, -9.70, 0.0, 0)                                      # (cut) steps back and turns out to read
for f, le, pi, ya, ti in ((2898, 2, 6, 0, 0), (2935, 4, 4, 25, 0), (3000, 10, 14, 70, 0), (3032, 14, 18, 75, 0), (3033, 24, 24, 0, 0),
                          (3120, 30, 30, 0, 0), (3180, 40, 34, 0, 0), (3205, 46, 38, 0, 0), (3225, 30, 26, 0, 0), (3235, 22, 20, 0, 0),
                          (3236, 4, 16, 0, 0), (3330, 3, 18, -3, 2), (3420, 2, 14, 2, 0), (3510, 2, 12, 0, 0)):
    s.body(f, le, pi, ya, ti)
s.fb(2898, 'officer', 8); s.fb(3012, 'officer2', 8); s.fb(3236, 'officer2', 6); s.fb(3330, 'eyeswide', 10); s.fb(3450, 'eyeswide', 10)
s.blink(2960, 3060, 3180, 3330, 3450)

# ================================================================== props
# ---- menu (B1): pages block + back cover flat on the counter, cover on a hinge empty at the spine
MENU_MAT_C = img_mat('MenuCover', os.path.join(TEX, 'menu_cover.png'), 0.45)
MENU_MAT_P = img_mat('MenuPage', os.path.join(TEX, 'menu_page.png'), 0.7)
MW, ML = 0.24, MENU_Y1 - MENU_Y0
mback = box('MenuBack', (SPX - MW / 2, (MENU_Y0 + MENU_Y1) / 2, TOPZ + 0.004), (MW, ML, 0.008), mat_basic('MenuLeather', '#125C60', 0.45), C_P, 0.002)
mpage = plane('MenuPageL', (SPX - MW / 2, (MENU_Y0 + MENU_Y1) / 2, TOPZ + 0.0085), (MW - 0.01, ML - 0.012), MENU_MAT_P, C_P)
mpage2 = box('MenuPagesR', (SPX + MW / 2, (MENU_Y0 + MENU_Y1) / 2, TOPZ + 0.006), (MW - 0.008, ML - 0.01, 0.012), mat_basic('Paper', '#FAF6EC', 0.7), C_P)
mpage3 = plane('MenuPageR', (SPX + MW / 2, (MENU_Y0 + MENU_Y1) / 2, TOPZ + 0.0125), (MW - 0.012, ML - 0.014), MENU_MAT_P, C_P)
HINGE = OBJ.new('MenuHinge', None); C_P.objects.link(HINGE); HINGE.location = (SPX, (MENU_Y0 + MENU_Y1) / 2, TOPZ + 0.014)
cov = box('MenuCoverSlab', (MW / 2, 0, 0.004), (MW, ML, 0.008), mat_basic('MenuLeather2', '#125C60', 0.45), C_P, 0.002); cov.parent = HINGE
covt = plane('MenuCoverTop', (MW / 2, 0, 0.0085), (MW - 0.004, ML - 0.004), MENU_MAT_C, C_P); covt.parent = HINGE
covi = plane('MenuCoverInner', (MW / 2, 0, -0.0005), (MW - 0.01, ML - 0.012), MENU_MAT_P, C_P, rot=(180, 0, 0)); covi.parent = HINGE
for f in range(1, 130, 2):
    HINGE.rotation_euler = (0, -math.radians(cover_theta(f)), 0); HINGE.keyframe_insert('rotation_euler', frame=f)
MENU = [mback, mpage, mpage2, mpage3, HINGE, cov, covt, covi]
for ob in (mback, mpage, mpage2, mpage3, cov, covt, covi): show_ranges(ob, [(1, 560)])   # the menu leaves with the dish arrival (out of frame)
# ---- the two dishes (plates + cloches), carried by the chef (baked from his hands) and set down at CL
PLATE_W = mk_plate('PlateW', 0.15, mat_basic('MelamineBeige', '#E3D3B2', 0.5)); PLATE_M = mk_plate('PlateM', 0.14)
CLO_W = mk_cloche('ClocheW'); CLO_M = mk_cloche('ClocheM')
# hospital soup on the beige tray: lidded bowl (soup2 glb), a paper cup, the WARD 4 label
try:
    soup = AS.place(AS.glb('soup2', 0.16, 'x'), C_P, (0, 0, 0), name='Soup'); tint_mats(soup)
except Exception as e: print('soup', e); soup = box('Soup', (0, 0, 0.03), (0.14, 0.14, 0.06), M['white'], C_P)
soup.parent = PLATE_W; soup.location = (-0.035, -0.02, 0.016)
cup = lathe('PaperCup', [(0, 0), (0.028, 0), (0.036, 0.085), (0.034, 0.086), (0.0, 0.086)], mat_basic('CupWhite', '#F3F3F0', 0.6), C_P)
cup.parent = PLATE_W; cup.location = (0.08, 0.05, 0.016)
lab = plane('WardLabel', (0, 0, 0), (0.075, 0.024), img_mat('WardM', os.path.join(TEX, 'ward.png'), 0.6), C_P, rot=(0, 0, 180))
lab.parent = PLATE_W; lab.location = (0.06, -0.10, 0.0175)
# steam cards over the soup (alpha noise, rising) 790-1000
stm = bpy.data.materials.new('Steam'); stm.use_nodes = True; N_ = stm.node_tree.nodes; L_ = stm.node_tree.links
for n_ in list(N_):
    if n_.type == 'BSDF_PRINCIPLED': N_.remove(n_)
tc_ = N_.new('ShaderNodeTexCoord'); nz_ = N_.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 3.0; nz_.inputs['Detail'].default_value = 3
L_.new(tc_.outputs['Generated'], nz_.inputs['Vector']); gr_ = N_.new('ShaderNodeTexGradient'); gr_.gradient_type = 'SPHERICAL'
mp_ = N_.new('ShaderNodeMapping'); mp_.inputs['Location'].default_value = (0.5, 0.5, 0.5); L_.new(tc_.outputs['Generated'], mp_.inputs['Vector'])
L_.new(mp_.outputs[0], gr_.inputs['Vector'])
mu_ = N_.new('ShaderNodeMath'); mu_.operation = 'MULTIPLY'; L_.new(nz_.outputs['Fac'], mu_.inputs[0]); L_.new(gr_.outputs['Fac'], mu_.inputs[1])
mu2 = N_.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; L_.new(mu_.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = 0.9
tr_ = N_.new('ShaderNodeBsdfTransparent'); em_ = N_.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (1, 1, 1, 1); em_.inputs['Strength'].default_value = 0.6
mx_ = N_.new('ShaderNodeMixShader'); L_.new(mu2.outputs[0], mx_.inputs[0]); L_.new(tr_.outputs[0], mx_.inputs[1]); L_.new(em_.outputs[0], mx_.inputs[2])
L_.new(mx_.outputs[0], N_['Material Output'].inputs[0])
STEAM = []
for k in range(3):
    st_ = plane('Steam%d' % k, (0, 0, 0), (0.12, 0.2), stm, C_P, rot=(90, 0, 25 * k)); st_.parent = PLATE_W
    st_.visible_shadow = False
    for f, z in ((760, 0.10), (1010, 0.30)):
        st_.location = (-0.035 + 0.02 * k, -0.02, z + 0.03 * k); st_.keyframe_insert('location', frame=f)
    show_ranges(st_, [(760, 1000)]); STEAM.append(st_)
# the cake on his plate (cake2 glb, 0.20 m) + the crooked pink rose + the $4.99 sticker on the plate rim
try:
    CAKE = AS.place(AS.glb('cake2', 0.20, 'x'), C_P, (0, 0, 0), name='Cake'); tint_mats(CAKE)
except Exception as e: print('cake', e); CAKE = lathe('Cake', [(0, 0), (0.1, 0), (0.1, 0.07), (0, 0.07)], M['white'], C_P)
CAKE.parent = PLATE_M; CAKE.location = (0, 0, 0.016); CAKE.rotation_euler = (0, 0, math.radians(180))
CAKE_TOP = 0.016 + 0.14 * 0.20 / 0.28 * 1.0
rose = bpy.data.objects.new('Rose', None); C_P.objects.link(rose); rose.parent = PLATE_M
rmat = mat_basic('RosePink', '#FF5FA2', 0.35, coat=0.5); lmat = mat_basic('RoseLeaf', '#3FAE4A', 0.4)
for k in range(7):
    a = k * 2.4; r_ = 0.004 + 0.0022 * k
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009 + 0.0012 * k, location=(r_ * math.cos(a), r_ * math.sin(a), 0.004 + 0.0006 * (7 - k)), segments=12, ring_count=8)
    pt = bpy.context.object; pt.scale = (1.0, 0.45, 0.65); pt.rotation_euler = (0.3, 0, a); pt.data.materials.append(rmat); link_to(pt, C_P); pt.parent = rose
for k in (0, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(0.022 * (1 if k else -0.6), 0.012 * (1 - 2 * k), 0.002), segments=10, ring_count=6)
    lf = bpy.context.object; lf.scale = (1.0, 0.4, 0.12); lf.rotation_euler = (0, 0.2, 0.6 + k * 2.3); lf.data.materials.append(lmat); link_to(lf, C_P); lf.parent = rose
rose.location = (-0.040, -0.024, 0.152); rose.rotation_euler = (0.35, -0.25, 0.4)
STK = plane('PriceSticker', (0, 0, 0), (0.05, 0.0275), img_mat('StickerM', os.path.join(TEX, 'sticker.png'), 0.35), C_P, rot=(0, 0, 0))
STK.parent = PLATE_M; STK.location = (0.075, -0.088, 0.0255); STK.rotation_euler = (math.radians(-6), 0, math.radians(-8))
# the receipt (face-down) on a small silver dish beside his plate
RC_MAT = two_sided('ReceiptM', os.path.join(TEX, 'receipt.png'), os.path.join(TEX, 'receipt_back.png'), 0.5)
RDISH = lathe('ReceiptDish', [(0, 0), (0.05, 0), (0.07, 0.008), (0.075, 0.012), (0.0, 0.004)], M['silver'], C_R)
RDISH.location = (-0.27, 0.66, TOPZ)
RC1 = plane('ReceiptDown', (-0.27, 0.66, TOPZ + 0.0075), (0.055, 0.112), RC_MAT, C_R, rot=(180, 0, -12))
# where the receipt's mesh UV top = +Y: face-down, so the camera sees its blank back with the faint print-through
# ---- bake the carried plates from the chef's hands (205-409), then they rest at CL; cloches sit on the plates until lifted
def bake_carry(plate, side, f0, f1, landing):
    # plate centre relative to the palm: from the landing pose at f1 (where the hand is keyed on the rim)
    Mh = bone_w(o.rig, ('Right' if side == 'R' else 'Left') + 'Hand', f1)
    rel = Mh.inverted() @ Matrix.Translation(landing)
    for f in range(f0, f1 + 1):
        Mh = bone_w(o.rig, ('Right' if side == 'R' else 'Left') + 'Hand', f)
        Mw = Mh @ rel; loc, rq, _ = Mw.decompose()
        # keep the plate level (only yaw follows): a waiter keeps a covered dish flat
        plate.location = loc; plate.rotation_euler = (0, 0, 0)
        plate.keyframe_insert('location', frame=f); plate.keyframe_insert('rotation_euler', frame=f)
    plate.location = landing; plate.keyframe_insert('location', frame=f1 + 1)
    for f in (1, f0 - 1):
        plate.location = V((-6, 1.1, -5)); plate.keyframe_insert('location', frame=f)
    if plate.animation_data:
        for fc in iter_fcurves(plate.animation_data.action):
            for k in fc.keyframe_points:
                if k.co.x <= f0 - 1: k.interpolation = 'CONSTANT'
STAGE_ONLY = os.environ.get('FM_QUICK')       # quick tests skip the per-frame bakes
ACT_FINAL = []
def finalize_all():
    for a in (mA, wA, oA, sA):
        a.finalize(breathe=True)
finalize_all()
if not STAGE_ONLY:
    bake_carry(PLATE_W, 'L', 2, 410, CL['W'])
    bake_carry(PLATE_M, 'R', 2, 410, CL['M'])
else:
    PLATE_W.location = CL['W']; PLATE_M.location = CL['M']
# cloches: children of the plates until the knob lift, then follow the chef's pinching hand, then rest on the counter
for clo, plate, side, f_on, f_off, down in ((CLO_W, PLATE_W, 'L', 755, 830, CLO_W_DOWN), (CLO_M, PLATE_M, 'R', 988, 1070, CLO_M_DOWN)):
    clo.parent = plate; clo.location = (0, 0, 0.016)
    if not STAGE_ONLY:
        sc.frame_set(f_on); vl.update(); w0 = clo.matrix_world.copy()
        clo.parent = None; clo.matrix_world = w0
        for f in (1, f_on - 1):
            sc.frame_set(f); vl.update()
            clo.location = plate.matrix_world.translation + V((0, 0, 0.016)); clo.keyframe_insert('location', frame=f)
        # before f_on: follow the plate exactly (bake every 2 frames while it moves)
        for f in range(1, f_on, 2):
            sc.frame_set(f); vl.update(); clo.location = plate.matrix_world.translation + V((0, 0, 0.016)); clo.keyframe_insert('location', frame=f)
        Mh = bone_w(o.rig, ('Right' if side == 'R' else 'Left') + 'Hand', f_on); rel = Mh.inverted() @ w0
        for f in range(f_on, f_off + 1):
            Mh = bone_w(o.rig, ('Right' if side == 'R' else 'Left') + 'Hand', f); loc = (Mh @ rel).translation
            clo.location = loc; clo.keyframe_insert('location', frame=f)
        clo.location = down + V((0, 0, 0.0)); clo.keyframe_insert('location', frame=f_off + 1)
# ---- party: the same cake (relinked = a second plate object with the same children data), the fork, hats, popper, streamers
PLATE_H2 = mk_plate('PlateH', 0.14)
CAKE2 = CAKE.copy(); C_P.objects.link(CAKE2); CAKE2.parent = PLATE_H2; CAKE2.location = CAKE.location; CAKE2.rotation_euler = CAKE.rotation_euler
rose2 = rose.copy(); C_P.objects.link(rose2); rose2.parent = PLATE_H2
for ch_ in rose.children:
    c2 = ch_.copy(); C_P.objects.link(c2); c2.parent = rose2
STK2 = STK.copy(); C_P.objects.link(STK2); STK2.parent = PLATE_H2
CAKE_ITEMS_H = [PLATE_H2, CAKE2, STK2] + [rose2] + list(rose2.children)
# carried by the daughter (pinch on the near rim with both hands: 1700-1769), then on the table at PLATE_H
for side in ('R', 'L'):
    sg = -1 if side == 'R' else 1
    for f in (1700, 1722, 1745):
        w.handL(side, f, (0.36, sg * 0.10, 1.00), (0.6, sg * 0.1, -0.25), (0.1, -sg * 1.0, 0.1), 1.0, 'low')
        w.grip(f, side, 'pinch')
    wd_ = (PLATE_H - V((HX + 0.62, 0.42, 0)));
# simpler: the plate is baked from her right hand (palm-up carry), set down at 1770
for side, sg in (('R', 1), ('L', -1)):
    w.hand(side, 1758, PLATE_H + V((0.17, sg * 0.10, 0.07)), V((-1, 0, -0.2)), V((0, -sg, 0.2)), 1.0, 'low')
    w.hand(side, 1770, PLATE_H + V((0.165, sg * 0.10, 0.03)), V((-1, 0, -0.25)), V((0, -sg, 0.2)), 1.0, 'low')
    w.grip(1770, side, 'pinch'); w.grip(1778, side, 'relaxed')
    w.hand(side, 1790, PLATE_H + V((0.30, sg * 0.14, 0.14)), V((-1, 0, -0.4)), V((0, -sg, 0.2)), 1.0, 'low')
    w.rest(side, 1815)
# the fork: on the plate rim after she sets the cake; she lifts it and offers it (2022-2140), lays it back (2290); he picks it up (2350)
FORK = bpy.data.objects.new('Fork', None); C_P.objects.link(FORK)
fm = mat_basic('ForkWhite', '#F5F5F2', 0.35)
fh = box('ForkHandle', (0, -0.055, 0.0), (0.012, 0.11, 0.004), fm, C_P, 0.0015); fh.parent = FORK
for k in range(4):
    tn = box('ForkTine', (-0.0066 + 0.0044 * k, 0.025, 0.002), (0.0022, 0.05, 0.003), fm, C_P); tn.parent = FORK
FORK_REST = PLATE_H + V((0.11, 0.0, 0.03)); FORK_YAW = 90
key_tf(FORK, 1, loc=FORK_REST + V((0, 0, -20)), rot=(0, 0, math.radians(FORK_YAW)))
key_tf(FORK, 1770, loc=FORK_REST)
# her offer: right hand pinches the fork off the rim at 2022, holds it out toward him (tines up) 2040-2140, lays it back 2290
w.hand('R', 2010, FORK_REST + V((0.06, 0.03, 0.08)), V((-1, 0.2, -0.4)), V((0, 0, -1)), 1.0, 'low'); w.grip(2010, 'R', 'relaxed')
w.hand('R', 2022, FORK_REST + V((0.045, 0.012, 0.025)), V((-1, 0.2, -0.3)), V((0, 0, -1)), 1.0, 'low'); w.grip(2022, 'R', 'pinch')
OFFER = PLATE_H + V((0.12, -0.20, 0.22))
w.hand('R', 2045, OFFER + V((0.05, 0.0, -0.02)), V((-0.8, -0.1, 0.5)), V((0, 1, 0)), 1.0, 'low')
w.hand('R', 2140, OFFER + V((0.05, 0.0, -0.02)), V((-0.8, -0.1, 0.5)), V((0, 1, 0)), 1.0, 'low')
w.hand('R', 2200, OFFER + V((0.08, 0.04, -0.06)), V((-0.8, -0.1, 0.4)), V((0, 1, 0)), 1.0, 'low')
w.hand('R', 2275, FORK_REST + V((0.045, 0.012, 0.06)), V((-1, 0.2, -0.3)), V((0, 0, -1)), 1.0, 'low')
w.hand('R', 2290, FORK_REST + V((0.045, 0.012, 0.025)), V((-1, 0.2, -0.3)), V((0, 0, -1)), 1.0, 'low'); w.grip(2290, 'R', 'pinch'); w.grip(2297, 'R', 'relaxed')
w.hand('R', 2310, FORK_REST + V((0.12, 0.04, 0.12)), V((-1, 0.2, -0.4)), V((0, 0, -1)), 1.0, 'low')
w.hand('R', 2340, V((HX + 0.40, 0.50, TZ + 0.03)), V((-1, 0.1, -0.1)), V((0, 0, -1)), 1.0, 'low'); w.grip(2340, 'R', 'relaxed')
# his pickup (right hand, fist round the handle) 2350, the crumb to the lips 2410-2425, fork down 2470
# director audit: no fist in the cake. He pinches the handle end (fingers along the fork, tines toward the cake), lifts, presses the
# tines into the cake's top edge, cuts a small piece and lifts it (the hand stays beside the cake, over the plate rim)
HD = FORK_REST + V((0.055, 0.0, 0.0))
m.hand('R', 2338, HD + V((0.0, 0.0, 0.07)), V((-1, 0, -0.2)), V((0, 0, -1)), 1.0, 'low'); m.grip(2338, 'R', 'relaxed')
m.hand('R', 2350, HD + V((0.0, 0.0, 0.025)), V((-1, 0, -0.15)), V((0, 0, -1)), 1.0, 'low'); m.grip(2350, 'R', 'pinch')
m.hand('R', 2366, HD + V((0.005, -0.02, 0.12)), V((-1, 0, -0.35)), V((0, 0, -1)), 1.0, 'low')
m.hand('R', 2378, HD + V((-0.005, 0.0, 0.15)), V((-0.85, 0, -0.53)), V((-0.5, 0, -0.85)), 1.0, 'low')
m.hand('R', 2388, HD + V((-0.015, 0.0, 0.12)), V((-0.85, 0, -0.53)), V((-0.5, 0, -0.85)), 1.0, 'low')
m.hand('R', 2398, HD + V((-0.03, -0.06, 0.21)), V((-0.8, -0.3, 0.1)), V((0, 0, -1)), 1.0, 'low')
LIPS = lambda f: mA.W(f, 0.17, -0.05, 1.12)
m.handL('R', 2412, (0.27, -0.07, 1.10), (-0.35, 0.25, 0.75), (0.1, 0.9, 0.2), 1.0, 'low')
m.handL('R', 2440, (0.29, -0.09, 1.07), (-0.35, 0.25, 0.75), (0.1, 0.9, 0.2), 1.0, 'low')
m.hand('R', 2475, FORK_REST + V((0.085, -0.03, 0.09)), V((0.1, 1, -0.4)), V((0.3, 0, -1)), 1.0, 'low')
m.hand('R', 2490, FORK_REST + V((0.085, -0.03, 0.05)), V((0.1, 1, -0.3)), V((0.3, 0, -1)), 1.0, 'low'); m.grip(2490, 'R', 'fist'); m.grip(2498, 'R', 'relaxed')
rest_table(m, 'R', 2520, 0.30, 0.26)
# ---- party hats (WOMAN-B and SECOND, from the time jump) and the officer cap (SECOND, from 2898)
def head_local(rig, bone, world_pt, f):
    return bone_w(rig, bone, f).inverted() @ V(world_pt)
try:
    HAT = AS.glb('partyhat', 0.15, 'z')
except Exception as e: print('hat', e); HAT = None
HATS = []
for a, f_from, f_to, tint in ((wA, 1367, 2582, None), (sA, 1, 2582, None)):
    if HAT is None: break
    h = AS.place(HAT, C_P, (0, 0, 0), name='Hat_' + a.name); tint_mats(h)
    rig = a.rig
    top = rig.pose.bones.get('mixamorig:HeadTop_End')
    sc.frame_set(1); vl.update()
    hb = rig.pose.bones['mixamorig:Head']; Mhd = rig.matrix_world @ hb.matrix
    topw = rig.matrix_world @ (top.head if top else hb.tail)
    up = (topw - Mhd.translation).normalized()
    base = topw - up * 0.03
    Lm = Mhd.inverted() @ (Matrix.Translation(base) @ up.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-10), 4, 'X'))
    attach(h, rig, 'Head', Lm)
    show_ranges(h, [(f_from, f_to)]); HATS.append(h)
# police cap: crown + band + visor, navy, on SECOND's head from 2898
cap = bpy.data.objects.new('OfficerCap', None); C_P.objects.link(cap)
navy = mat_basic('CapNavy', '#1A2744', 0.5); visor = mat_basic('Visor', '#0D0F14', 0.25)
cr_ = lathe('CapCrown', [(0, 0.075), (0.115, 0.07), (0.12, 0.06), (0.098, 0.03), (0.096, 0.0), (0, 0.0)], navy, C_P); cr_.parent = cap
bd_ = lathe('CapBand', [(0.097, 0.0), (0.099, 0.0), (0.099, 0.03), (0.097, 0.03)], mat_basic('CapBand', '#0B0D12', 0.4), C_P); bd_.parent = cap
bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.006, location=(0.07, 0, 0.0)); vz = bpy.context.object; vz.name = 'CapVisor'
vz.scale = (0.75, 1.0, 1.0); vz.rotation_euler = (0, math.radians(18), 0); vz.data.materials.append(visor); link_to(vz, C_P); vz.parent = cap
sc.frame_set(1); vl.update()
hb = sA.rig.pose.bones['mixamorig:Head']; Mhd = sA.rig.matrix_world @ hb.matrix; topb = sA.rig.pose.bones.get('mixamorig:HeadTop_End')
topw = sA.rig.matrix_world @ (topb.head if topb else hb.tail); up = (topw - Mhd.translation).normalized()
fwd_ = (sA.rig.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()   # rig faces +X in rest
capM = Matrix.Translation(topw - up * 0.07)
Rm = Matrix((fwd_.cross(up).cross(up) * -1, up.cross(fwd_), up)).transposed() if False else up.to_track_quat('Z', 'X').to_matrix()
attach(cap, sA.rig, 'Head', Mhd.inverted() @ (capM @ Rm.to_4x4()))
for ch_ in [cap] + list(cap.children): pass
show_ranges(cr_, [(2898, 3510)]); show_ranges(bd_, [(2898, 3510)]); show_ranges(vz, [(2898, 3510)])
# ---- material switches: WOMAN A (lavender knit, grey-streaked hair) -> B (original) at 1367; SECOND maroon -> navy at 2898;
#      MAIN's hair greys 1340-1400
def shirt_key(prefix, frames):
    mtl = bpy.data.materials.get(prefix + '_Shirt')
    g = next((n_ for n_ in mtl.node_tree.nodes if n_.type == 'GROUP' and n_.node_tree and n_.node_tree.name.startswith('ShirtSwap')), None)
    if g is None: print('no ShirtSwap', prefix); return
    for f, use_orig, col in frames:
        g.inputs['Use Original'].default_value = use_orig; g.inputs['Use Original'].keyframe_insert('default_value', frame=f)
        if col:
            g.inputs['Shirt Colour'].default_value = (*srgb(col), 1); g.inputs['Shirt Colour'].keyframe_insert('default_value', frame=f)
    consts(mtl.node_tree)
shirt_key('Woman', [(1, 0.0, '#9C86C9'), (1366, 0.0, '#9C86C9'), (1367, 1.0, None)])
shirt_key('Second', [(1, 1.0, '#1A2744'), (2897, 1.0, None), (2898, 0.0, '#1A2744')])
def hair_grey(mname, frames):
    mtl = bpy.data.materials.get(mname); N_ = mtl.node_tree.nodes; L_ = mtl.node_tree.links
    P_ = next(n_ for n_ in N_ if n_.type == 'BSDF_PRINCIPLED')
    src = P_.inputs['Base Color'].links[0].from_socket
    mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'GreyMix'; mx.inputs[7].default_value = (*srgb('#B9B6B0'), 1)
    L_.new(src, mx.inputs[6]); L_.new(mx.outputs[2], P_.inputs['Base Color'])
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; tc = N_.new('ShaderNodeTexCoord'); L_.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N_.new('ShaderNodeMapRange'); L_.new(nz.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.42; mr.inputs['From Max'].default_value = 0.58
    amt = N_.new('ShaderNodeValue'); amt.name = 'GreyAmt'
    mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; L_.new(mr.outputs['Result'], mu.inputs[0]); L_.new(amt.outputs[0], mu.inputs[1])
    L_.new(mu.outputs[0], mx.inputs['Factor'])
    for f, v in frames:
        amt.outputs[0].default_value = v; amt.outputs[0].keyframe_insert('default_value', frame=f)
    return mtl
hair_grey('Woman_Hair', [(1, 0.6), (1366, 0.6), (1367, 0.0)]); consts(bpy.data.materials['Woman_Hair'].node_tree)
def main_hair_dark_temples(mname, frames):
    # director v204 review: MAIN's hair reads near-black all film; 'years later' = a little grey at the temples only
    mtl = bpy.data.materials.get(mname); N_ = mtl.node_tree.nodes; L_ = mtl.node_tree.links
    P_ = next(n_ for n_ in N_ if n_.type == 'BSDF_PRINCIPLED')
    src = P_.inputs['Base Color'].links[0].from_socket
    dk = N_.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.inputs[0].default_value = 0.72; dk.inputs[7].default_value = (*srgb('#120E0C'), 1)
    L_.new(src, dk.inputs[6])
    mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'TempleGrey'; mx.inputs[7].default_value = (*srgb('#A9A6A0'), 1)
    L_.new(dk.outputs[2], mx.inputs[6]); L_.new(mx.outputs[2], P_.inputs['Base Color'])
    tc = N_.new('ShaderNodeTexCoord'); sx = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc.outputs['Object'], sx.inputs[0])
    ab = N_.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L_.new(sx.outputs['Y'], ab.inputs[0])
    def mr(sock, a, b):
        m_ = N_.new('ShaderNodeMapRange'); m_.clamp = True; L_.new(sock, m_.inputs['Value'])
        m_.inputs['From Min'].default_value = a; m_.inputs['From Max'].default_value = b; return m_.outputs['Result']
    side = mr(ab.outputs[0], 0.055, 0.082); low = mr(sx.outputs['Z'], 1.70, 1.635); front = mr(sx.outputs['X'], -0.03, 0.03)
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; L_.new(tc.outputs['Object'], nz.inputs['Vector'])
    salt = mr(nz.outputs['Fac'], 0.45, 0.6)
    m1 = N_.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L_.new(side, m1.inputs[0]); L_.new(low, m1.inputs[1])
    m2 = N_.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L_.new(m1.outputs[0], m2.inputs[0]); L_.new(front, m2.inputs[1])
    m3 = N_.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; L_.new(m2.outputs[0], m3.inputs[0]); L_.new(salt, m3.inputs[1])
    amt = N_.new('ShaderNodeValue'); amt.name = 'TempleAmt'
    m4 = N_.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; m4.use_clamp = True; L_.new(m3.outputs[0], m4.inputs[0]); L_.new(amt.outputs[0], m4.inputs[1])
    L_.new(m4.outputs[0], mx.inputs[0])
    for f, v in frames:
        amt.outputs[0].default_value = v; amt.outputs[0].keyframe_insert('default_value', frame=f)
main_hair_dark_temples('Main_Hair', [(1, 0.0), (1340, 0.0), (1400, 0.85)])
# ---- tears (WOMAN-A): two drops slide down from the lower lids (Child Of the head bone, keyed local path) 880-1000
sc.frame_set(1); vl.update()
Mhd = wA.rig.matrix_world @ wA.rig.pose.bones['mixamorig:Head'].matrix
eyes = [wA.rig.matrix_world @ wA.rig.pose.bones['mixamorig:' + b].head for b in ('LeftEye', 'RightEye')]
tm = mat_basic('Tear', '#DDEEFF', 0.02); tm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.6
tm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 1, 1, 1); tm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.6
fwdw = (wA.rig.matrix_world.to_3x3() @ (Matrix.Rotation(math.radians(90), 3, 'Z') @ V((1, 0, 0)))).normalized()
TEARS = []
for k, e in enumerate(eyes):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0035, segments=10, ring_count=6); t_ = bpy.context.object; t_.name = 'Tear%d' % k
    t_.scale = (1, 1, 1.6); t_.data.materials.append(tm); link_to(t_, C_P)
    fw = (V((0, 1, 0)))                      # she faces +Y in the restaurant
    p0 = e + fw * 0.018 + V((0, 0, -0.016)); p1 = p0 + V((0, 0.004, -0.045)) + (V((0.006, 0, 0)) if k else V((-0.006, 0, 0)))
    c_ = t_.constraints.new('CHILD_OF'); c_.target = wA.rig; c_.subtarget = 'mixamorig:Head'; c_.inverse_matrix = Matrix.Identity(4)
    for f, p in ((880 + 25 * k, p0), (950 + 20 * k, p1)):
        t_.location = Mhd.inverted() @ p; t_.keyframe_insert('location', frame=f)
    show_ranges(t_, [(880 + 25 * k, 1000)]); TEARS.append(t_)
# ---- popper + streamers (B8)
popm = mat_basic('PopperGold', '#F2C14E', 0.3, 0.6)
POP = lathe('Popper', [(0, 0), (0.012, 0.0), (0.03, 0.09), (0.0, 0.09)], popm, C_P)
Mh = bone_w(sA.rig, 'RightHand', 1440)
POP.matrix_world = Mh @ Matrix.Translation((0, 0.08, 0.03)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
child_of(POP, sA.rig, 'RightHand', 1440)
show_ranges(POP, [(1, 1700)])
STREAM = []
scol = ['#FF4F8B', '#FFD23F', '#3FC5F0', '#7CE05A', '#B36BFF', '#FF8A3D']
for k in range(12):
    cu = bpy.data.curves.new('Streamer%d' % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0; cu.extrude = 0.004
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    ang = 2 * math.pi * k / 12; R_ = random.Random(k)
    for i, bp in enumerate(sp.bezier_points):
        t = i / 3.0; bp.co = (0.0, t * 0.5, t * 0.15 * math.sin(i * 2 + k)); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    so = OBJ.new('Streamer%d' % k, cu); C_P.objects.link(so); cu.materials.append(emit_mat('Str%d' % k, scol[k % 6], 1.5) if False else mat_basic('Str%d' % k, scol[k % 6], 0.5))
    sc.frame_set(1494); vl.update(); p0 = POP.matrix_world @ V((0, 0, 0.09))
    aim = V((math.cos(ang) * 0.6, math.sin(ang) * 0.6, 1.6)).normalized()
    key_tf(so, 1, loc=p0, scale=0.001); key_tf(so, 1493, loc=p0, scale=0.001)
    key_tf(so, 1495, loc=p0, rot=aim.to_track_quat('Y', 'Z').to_euler(), scale=0.3)
    key_tf(so, 1508, loc=p0 + aim * 0.9, scale=1.0)
    land = V((HX - 1.1 + R_.uniform(-0.8, 1.6), R_.uniform(0.3, 1.4), TOPZ + 0.004 if R_.random() < 0.6 else 0.004))
    key_tf(so, 1560, loc=land, rot=(R_.uniform(-0.2, 0.2), R_.uniform(-0.2, 0.2), R_.uniform(0, 6.28)), scale=1.0)
    show_ranges(so, [(1494, 2582)]); STREAM.append(so)
# ---- party lights: the switch flips at 1460, string bulbs + key/fill/ceiling on at 1462
for f, on in ((1, 0), (1461, 0), (1462, 1)):
    M['sl'].node_tree.nodes['E'].inputs['Strength'].default_value = 8.0 * on
    M['sl'].node_tree.nodes['E'].inputs['Strength'].keyframe_insert('default_value', frame=f)
    for lt, e in ((H_KEY, 320), (H_FILL, 150), (H_CEIL, 260)):
        lt.data.energy = e * on; lt.data.keyframe_insert('energy', frame=f)
    H_DUSK.data.energy = 420 if not on else 60; H_DUSK.data.keyframe_insert('energy', frame=f)
    SW.rotation_euler = (math.radians(-8 if on else 8), 0, 0); SW.keyframe_insert('rotation_euler', frame=f)
consts(M['sl'].node_tree); consts(SW)
for lt in (H_KEY, H_FILL, H_CEIL, H_DUSK): consts(lt.data)
# ---- the cake baked from the daughter's hands (1700-1769), then resting at PLATE_H (the B4 composition)
def bake_plate_between(plate, a, f0, f1, landing):
    Mr = bone_w(a.rig, 'RightHand', f1); Ml = bone_w(a.rig, 'LeftHand', f1)
    mid1 = (Mr.translation + Ml.translation) / 2
    fw1 = yawd(a.at(f1)[3]) @ V((1, 0, 0)); off_l = yawd(a.at(f1)[3]).inverted() @ (landing - mid1)   # offset in her facing frame
    for f in range(f0, f1 + 1):
        Mr = bone_w(a.rig, 'RightHand', f); Ml = bone_w(a.rig, 'LeftHand', f)
        plate.location = (Mr.translation + Ml.translation) / 2 + yawd(a.at(f)[3]) @ off_l; plate.keyframe_insert('location', frame=f)
    plate.location = landing; plate.keyframe_insert('location', frame=f1 + 1)
    for f in (1, f0 - 1):
        plate.location = V((HX + 6, 3, -5)); plate.keyframe_insert('location', frame=f)
    for fc in iter_fcurves(plate.animation_data.action):
        for k in fc.keyframe_points:
            if k.co.x <= f0 - 1: k.interpolation = 'CONSTANT'
# (performances were finalized above; the late hand keys added after finalize are already plain IK/finger keys on the rigs)
if not STAGE_ONLY:
    bake_plate_between(PLATE_H2, wA, 1700, 1769, PLATE_H)
    for f in range(1700, 1770):       # the fork rides on the plate rim during the carry
        sc.frame_set(f); vl.update()
        FORK.location = PLATE_H2.matrix_world.translation + (FORK_REST - PLATE_H); FORK.keyframe_insert('location', frame=f)
    key_tf(FORK, 1699, loc=FORK_REST + V((0, 0, -20)))
    for fc in iter_fcurves(FORK.animation_data.action):
        for k in fc.keyframe_points:
            if k.co.x <= 1699: k.interpolation = 'CONSTANT'
else:
    PLATE_H2.location = PLATE_H
# fork motion: on the rim 1770-2021, in her pinch 2022-2289, on the rim 2290-2349, in his fist 2350-2489, on the rim after
def fork_follow(a, side, f0, f1, rel_from_rest=True):
    bn = ('Right' if side == 'R' else 'Left') + 'Hand'
    sc.frame_set(f0); vl.update(); Mh = bone_w(a.rig, bn, f0)
    rel = Mh.inverted() @ FORK.matrix_world
    for f in range(f0, f1 + 1):
        Mh = bone_w(a.rig, bn, f); FORK.matrix_world = Mh @ rel
        FORK.keyframe_insert('location', frame=f); FORK.keyframe_insert('rotation_euler', frame=f)
if not STAGE_ONLY:
    sc.frame_set(2021); vl.update()
    fork_follow(wA, 'R', 2022, 2289)
    key_tf(FORK, 2290, loc=FORK_REST, rot=(0, 0, math.radians(FORK_YAW)))
    sc.frame_set(2349); vl.update(); key_tf(FORK, 2349, loc=FORK_REST, rot=(0, 0, math.radians(FORK_YAW)))
    fork_follow(mA, 'R', 2350, 2489)
    key_tf(FORK, 2490, loc=FORK_REST + V((0.0, -0.02, 0)), rot=(0, 0, math.radians(FORK_YAW + 10)))
# crumb on the fork tines 2384-2424
CRUMB = box('Crumb', (0, 0, 0), (0.020, 0.016, 0.017), mat_basic('CrumbCake', '#FFF4E4', 0.6), C_P, 0.003)   # a small cut piece
c_ = CRUMB.constraints.new('CHILD_OF'); c_.target = FORK; c_.inverse_matrix = Matrix.Identity(4); CRUMB.location = (0, 0.04, 0.004)
show_ranges(CRUMB, [(2389, 2424)])
# ---- car: wheel rim targets, the drive (streetlight sweep on the glass), brake, the red Volvo, impact, glass cubes, airbag
# director audit (v204): the hands floated. The real rim (fitted to the wheel mesh Object_2): centre (CX+1.237, -9.246, 0.952),
# radius 0.233, normal toward the driver (0, -0.873, 0.487). Grip at ten-to-two: palm on the back of the rim, fingers wrap it.
WHEEL_C = V((CX + 1.237, -9.246, 0.952)); WHEEL_N = V((0, -0.873, 0.487)).normalized(); WHEEL_R = 0.233
WHEEL_UP = (V((0, 0, 1)) - WHEEL_N * WHEEL_N.z).normalized(); WHEEL_X = WHEEL_UP.cross(WHEEL_N).normalized()
if WHEEL_X.x < 0: WHEEL_X = -WHEEL_X
def rim(angle_deg, r=WHEEL_R):
    a = math.radians(angle_deg)
    return WHEEL_C + r * (math.cos(a) * WHEEL_X + math.sin(a) * WHEEL_UP)
def rim_grip(side, f, ang, wob=0.0):
    a = math.radians(ang); radial = (math.cos(a) * WHEEL_X + math.sin(a) * WHEEL_UP).normalized()
    pc = rim(ang, WHEEL_R - 0.018) + WHEEL_N * 0.030          # palm just behind and inside the rim
    m.hand(side, f, pc + WHEEL_UP * wob, radial, -WHEEL_N, 1.0, 'low'); m.grip(f, side, 'fist')
for k, f in enumerate(range(2583, 2836, 12)):              # both hands on the rim through the drive and the stop; tiny steering
    w_ = 0.006 * math.sin(k * 0.9)
    rim_grip('L', f, 152 + 3 * math.sin(k * 0.7), w_); rim_grip('R', f, 28 + 3 * math.sin(k * 0.7), -w_)
for k, f in enumerate((2715, 2722, 2745, 2752)):           # right fingers tap the rim at the light (relaxed <-> fist)
    m.grip(f, 'R', 'relaxed' if k % 2 == 0 else 'fist')
rim_grip('L', 2826, 152); rim_grip('R', 2826, 28)          # he braces at the impact
# the car really drives up to the light (14 m, braking) 2583-2690; MAIN, his IK targets and the camera ride along (Child Of the car,
# inverse = the car at its stop, so nothing moves after 2690)
DRIVE = [(1, -14.0), (2583, -14.0), (2620, -7.6), (2655, -2.6), (2690, 0.0)]
# hold keys around every root jump so no IK target interpolates across sets
lap(m, 'R', 1366); lap(m, 'L', 1366); lap(m, 'R', 1367); lap(m, 'L', 1367); lap(m, 'R', 1466); lap(m, 'L', 1466)
lap(m, 'R', 2582); lap(m, 'L', 2582)
rest_table(w, 'R', 1366, 0.33, 0.18); rest_table(w, 'L', 1366, 0.33, 0.18); w.rest('R', 1367); w.rest('L', 1367)
w.handL('R', 1367, (0.25, -0.2, 0.9), (0.2, 0, -1), (0, 1, 0), 0.0, 'low'); w.handL('L', 1367, (0.25, 0.2, 0.9), (0.2, 0, -1), (0, -1, 0), 0.0, 'low')
s.rest('R', 2897); s.rest('L', 2897)
s.handL('R', 2898, (0.32, -0.22, 1.05), (0.6, 0.1, -0.3), (0, 1, 0), 1.0, 'low'); s.handL('L', 2898, (0.20, 0.22, 0.95), (0.2, 0.1, -1), (0, -1, 0), 0.0, 'low')
# the red Volvo: a control empty at the red car's centre (nose = -Y in the asset), skids in from the left, hits the driver door at 2836
VCTL = OBJ.new('VolvoCtl', None); C_C.objects.link(VCTL)
if VOLVO is not None:
    vl.update()
    pts = [o_.matrix_world @ V(c) for o_ in VOLVO_MESHES for c in o_.bound_box]
    vc = V([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)]); vc.z = 0
    VCTL.location = vc; vl.update()
    VOLVO.parent = VCTL; VOLVO.matrix_parent_inverse = VCTL.matrix_world.inverted()
    # path: (x, y, heading) where heading 0 = nose +X (asset nose -Y => yaw +90)
    IMPACT = V((CX + 0.52 - 2.25 * 0.82, -9.70 + 2.25 * 0.57, 0))
    path = [(2600, CX - 45, -5.5, 0), (2700, CX - 30, -5.5, 0), (2780, CX - 11, -6.0, -5), (2815, CX - 5.0, -7.0, -18), (2836, IMPACT.x, IMPACT.y, -35)]
    for f, x, y, hd in path: key_tf(VCTL, f, loc=(x, y, 0), rot=(0, 0, math.radians(hd + 90)))
    key_tf(VCTL, 2860, loc=IMPACT + V((-0.48, 0.32, 0)), rot=(0, 0, math.radians(-31 + 90)))   # rebounds: the stove-in door shows
    key_tf(VCTL, 2898, loc=IMPACT + V((-0.60, 0.40, 0)), rot=(0, 0, math.radians(-28 + 90)))
    key_tf(VCTL, 1, loc=(CX - 40, -3.2, 0), rot=(0, 0, math.radians(90)))
    # headlights: two emissive discs + a spot (visible as growing glow in his window)
    hlm = emit_mat('Headlamp', '#FFF6DD', 120)
    for sgn in (-1, 1):
        hl = lathe('Headlamp%d' % (sgn + 1), [(0, 0), (0.09, 0), (0.09, 0.01), (0, 0.012)], hlm, C_C)
        hl.parent = VCTL; hl.location = (sgn * 0.62, -2.30, 0.62); hl.rotation_euler = (math.radians(90), 0, 0); hl.visible_shadow = False
    spl = bpy.data.lights.new('VolvoBeam', 'SPOT'); spl.energy = 4000; spl.spot_size = math.radians(55); spl.color = srgb('#FFF3D6')
    spo = OBJ.new('VolvoBeam', spl); C_C.objects.link(spo); spo.parent = VCTL; spo.location = (0, -2.4, 0.7); spo.rotation_euler = (math.radians(95), 0, 0)
# v205: the red car's nose crumples on the impact too: a world-aligned lattice round its body at the impact (parented to its glb root,
# like MAIN's car), points near its nose driven back along its heading with noise
if VOLVO is not None:
    sc.frame_set(2836); vl.update()
    _vc = VCTL.matrix_world.translation.copy()
    vb = [p_ for o_ in VOLVO_MESHES for p_ in [o_.matrix_world @ V(c) for c in o_.bound_box] if (p_ - _vc).length < 3.6]
    vmn = V([min(p[i] for p in vb) for i in range(3)]); vmx = V([max(p[i] for p in vb) for i in range(3)])
    vlat = bpy.data.lattices.new('VolvoDentLat'); vlat.points_u = 9; vlat.points_v = 9; vlat.points_w = 4
    vlat.interpolation_type_u = vlat.interpolation_type_v = vlat.interpolation_type_w = 'KEY_LINEAR'
    VLAT = OBJ.new('VolvoDentLat', vlat); C_C.objects.link(VLAT)
    NU, NV, NW = 8, 8, 3
    vd_ = vmx - vmn + V((0.06, 0.06, 0.06)); VLAT.location = (vmn + vmx) / 2; VLAT.scale = (vd_.x / NU, vd_.y / NV, vd_.z / NW); vl.update()
    Ml = Matrix.LocRotScale(VLAT.location.copy(), None, vd_)     # maps normalised (-0.5..0.5) lattice coords to world
    VLAT.parent = VOLVO; VLAT.matrix_parent_inverse = VOLVO.matrix_world.inverted()   # VOLVO is evaluated (its meshes gave the bbox)
    hd = math.radians(-35); HEADV = V((math.cos(hd), math.sin(hd), 0)); NOSEP = IMPACT + HEADV * 2.25
    RV = random.Random(31); nmoved = 0
    for pt in vlat.points:
        c0n = V((pt.co_deform[0] / NU, pt.co_deform[1] / NV, pt.co_deform[2] / NW)); wp = Ml @ c0n; d_ = (V((wp.x, wp.y, 0)) - V((NOSEP.x, NOSEP.y, 0))).length
        k_ = max(0.0, 1.0 - d_ / 1.3)
        if k_ <= 0: continue
        push = -HEADV * (0.55 * k_) + V((RV.uniform(-0.12, 0.12), RV.uniform(-0.12, 0.12), RV.uniform(-0.14, 0.1))) * k_
        if wp.z > (vmn.z + vmx.z) / 2: push.z += 0.13 * k_                          # bonnet buckles up
        lp = Ml.inverted().to_3x3() @ push; c0 = pt.co_deform
        pt.co_deform = (c0[0] + lp.x * NU, c0[1] + lp.y * NV, c0[2] + lp.z * NW); nmoved += 1
    print('VOLVO_DENT points', nmoved, [round(x,2) for x in vmn], [round(x,2) for x in vmx], [round(x,2) for x in NOSEP])
    for o_ in VOLVO_MESHES:
        md = o_.modifiers.new('Dent', 'LATTICE'); md.object = VLAT
        for f_, v_ in ((1, 0.0), (2836, 0.0), (2839, 0.8), (2841, 1.0)): md.strength = v_; md.keyframe_insert('strength', frame=f_)
# MAIN's car: moves 0.5 m right and yaws 9 deg on impact (2836-2850); the wreck later keeps that pose
CAR0 = CAR.location.copy() if CAR else None
# ---- v204 (director audit): the cabin was flat untextured white/grey. Every near-grey material face inside the car is re-assigned
# by region (car-local, from the face centre): fabric seats, vinyl door cards, plastic dash, headliner, carpet; outside the cabin -> chrome
def _bumped(name, hexc, rough, scale, strength, sheen=0.0, metal=0.0, wave=False):
    m_ = mat_basic(name, hexc, rough, metal); nt = m_.node_tree; pb = nt.nodes['Principled BSDF']
    if sheen: pb.inputs['Sheen Weight'].default_value = sheen
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 6.0; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    src = nz.outputs['Fac']
    if wave:                                                  # woven: noise x fine waves
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = scale * 0.6; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(nz.outputs['Fac'], mu.inputs[0]); nt.links.new(wv.outputs['Fac'], mu.inputs[1]); src = mu.outputs[0]
        cr = nt.nodes.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (*srgb(hexc), 1)
        dk = srgb(hexc); cr.inputs[7].default_value = (dk[0] * 0.72, dk[1] * 0.72, dk[2] * 0.72, 1); nt.links.new(src, cr.inputs[0])
        nt.links.new(cr.outputs[2], pb.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(src, bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], pb.inputs['Normal']); return m_
CABIN = {'seat': _bumped('CarSeatFabric', '#5E4C40', 0.88, 420.0, 0.25, sheen=0.35, wave=True),
         'door': _bumped('CarDoorVinyl', '#4A3D36', 0.55, 160.0, 0.08),
         'dash': _bumped('CarDashPlastic', '#2C2E31', 0.62, 260.0, 0.06),
         'head': _bumped('CarHeadliner', '#CDC4B2', 0.92, 700.0, 0.10, sheen=0.2),
         'floor': _bumped('CarCarpet', '#262628', 1.0, 900.0, 0.3),
         'trim': _bumped('CarTrimPlastic', '#3A3C3F', 0.5, 300.0, 0.04),
         'chrome': mat_basic('CarChrome', '#D9DCDE', 0.16, 1.0)}
def _greyish(m_):
    if m_ is None or not m_.use_nodes or m_.name in ('VAZ_2103', 'Fenster') or 'Standardmater101' in m_.name: return False
    pb = m_.node_tree.nodes.get('Principled BSDF')
    if pb is None or pb.inputs['Base Color'].links: return False
    c_ = pb.inputs['Base Color'].default_value[:3]
    return max(c_) - min(c_) < 0.12 and max(c_) > 0.28
def _region(p):                       # p in world coordinates with the car at CAR0
    cx = CX + 1.55
    if not (-11.30 < p.y < -8.20): return 'chrome' if p.z < 0.75 else 'trim'
    if p.z > 1.28: return 'head'
    if p.z < 0.30: return 'floor'
    if p.y > -9.42 and p.z > 0.60: return 'dash'
    if abs(p.x - cx) > 0.66: return 'door'
    if p.z < 1.05: return 'seat'
    return 'trim'
if CAR:
    _toCar0 = Matrix.Translation(CAR.location.copy()).inverted()
    nre = 0
    for o_ in CAR_MESHES:
        me = o_.data; slots = [ms_.material for ms_ in o_.material_slots]
        if not any(_greyish(m_) for m_ in slots): continue
        idx = {}
        Mw = o_.matrix_world
        for poly in me.polygons:
            if not _greyish(slots[poly.material_index]): continue
            pw = Mw @ poly.center; pw = pw - CAR.matrix_world.translation + CAR.location   # (car not yet keyed here)
            r_ = _region(pw)
            if r_ not in idx:
                me.materials.append(CABIN[r_]); idx[r_] = len(me.materials) - 1
            poly.material_index = idx[r_]; nre += 1
    print('CABIN_FACES', nre)
if CAR:
    for f_, dy_ in DRIVE: key_tf(CAR, f_, loc=CAR0 + V((0, dy_, 0)), rot=(0, 0, 0))
    key_tf(CAR, 2836, loc=CAR0, rot=(0, 0, 0))
    key_tf(CAR, 2850, loc=CAR0 + V((0.45, 0.06, 0)), rot=(0, 0, math.radians(-8)))
    sc.frame_set(2700); vl.update(); CAR_M0 = CAR.matrix_world.copy(); _inv = CAR_M0.inverted()   # the car at its stop, as keyed (0.001 glb scale)
    def ride_with_car(ob, wins=((2583, 2690),)):
        cn = ob.constraints.new('CHILD_OF'); cn.name = 'RideCar'; cn.target = CAR; cn.inverse_matrix = _inv.copy()
        cn.set_inverse_pending = False
        cn.influence = 0.0; cn.keyframe_insert('influence', frame=1)
        for f0, f1 in wins:
            for f_, v_ in ((f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)):
                cn.influence = v_; cn.keyframe_insert('influence', frame=f_)
        if ob.animation_data and ob.animation_data.action:
            for fc in iter_fcurves(ob.animation_data.action):
                if 'RideCar' in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    RIDERS = [mA.root] + [t for side in ('L', 'R') for t in mA.ikt[side][:2]]
    for ob in RIDERS: ride_with_car(ob, ((2583, 2690), (2836, 2897)))   # the drive, and the shove of the impact
    key_tf(CAR, 2850, loc=CAR0 + V((0.45, 0.06, 0)), rot=(0, 0, math.radians(-8)))
# glass cubes burst inward/outward from the driver window at 2836
GLASS = []
gm = mat_basic('SafetyGlass', '#CFEFFF', 0.05, emit=0.8, emit_col='#EAF8FF'); gm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.6
GW = V((CX + 1.17 - 0.38, -9.80, 1.12))
for k in range(70):
    R_ = random.Random(100 + k)
    bpy.ops.mesh.primitive_cube_add(size=0.022 + R_.uniform(0, 0.02)); g = bpy.context.object; g.name = 'Glass%d' % k
    g.data.materials.append(gm); link_to(g, C_C)
    p0 = GW + V((0, R_.uniform(-0.35, 0.35), R_.uniform(-0.15, 0.15)))
    v_ = V((R_.uniform(0.4, 1.8), R_.uniform(-0.6, 0.6), R_.uniform(-0.2, 0.8)))
    key_tf(g, 2836, loc=p0, rot=(0, 0, 0));
    for i, f in enumerate(range(2838, 2872, 4)):
        t = (f - 2836) / 60.0; p = p0 + v_ * t + V((0, 0, -4.9 * t * t))
        p.z = max(p.z, 0.45); key_tf(g, f, loc=p, rot=(t * 9 * R_.random(), t * 7, t * 5))
    show_ranges(g, [(2836, 2897)]); GLASS.append(g)
# airbag from the wheel hub (2845-2875), fills toward the passenger camera, stays (B18 starts on it); deflated in the wreck
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, segments=32, ring_count=16); AB = bpy.context.object; AB.name = 'Airbag'
abm = mat_basic('AirbagFabric', '#F2F2EE', 0.75); AB.data.materials.append(abm); link_to(AB, C_C)
for p_ in AB.data.polygons: p_.use_smooth = True
sb = AB.modifiers.new('Seam', 'WAVE'); sb.height = 0.006; sb.width = 0.05; sb.speed = 0.0
AB.location = WHEEL_C + WHEEL_N * 0.05
if CAR: AB.parent = CAR; AB.matrix_parent_inverse = CAR_M0.inverted()   # stays on the wheel when the car is shoved
key_tf(AB, 2852, scale=(0.02, 0.02, 0.02)); key_tf(AB, 2860, scale=(0.85, 0.55, 0.80)); key_tf(AB, 2866, scale=(0.80, 0.60, 0.78))   # (fills while we are outside)
key_tf(AB, 2897, scale=(0.80, 0.60, 0.78)); key_tf(AB, 2898, scale=(0.65, 0.22, 0.55))
key_tf(AB, 2852, loc=WHEEL_C + WHEEL_N * 0.02); key_tf(AB, 2860, loc=WHEEL_C + WHEEL_N * 0.20)
key_tf(AB, 2897, loc=WHEEL_C + WHEEL_N * 0.20); key_tf(AB, 2898, loc=WHEEL_C + WHEEL_N * 0.06 + V((0, 0, -0.06)))
show_ranges(AB, [(2852, 3510)])
# impact flash (white bloom capped at ~85%: an emissive card behind the windows + light) 2836-2842
FL = point('ImpactFlash', GW + V((-0.8, 0.0, 0.0)), 0.0, '#FFFFFF', 0.4, C_C)
for f, e in ((2835, 0), (2836, 6000), (2839, 4000), (2842, 0)): FL.data.energy = e; FL.data.keyframe_insert('energy', frame=f)
# streetlight sweep over the car while "driving" (2583-2680): warm area lights sliding past overhead
SWEEP = []
for k in range(3):
    lt = area('DriveSweep%d' % k, (0, 0, 0), (0, 0, -1), 0.0, 1.2, '#FFC47A', C_C)
    for f0 in (2583 + 32 * k,):
        for f, dy, e in ((f0, 4.0, 0), (f0 + 4, 3.0, 900), (f0 + 26, -3.5, 900), (f0 + 30, -4.5, 0)):
            lt.location = V((CX + 1.17 - 0.6, -9.6 + dy, 2.6)); lt.data.energy = 0
            lt.keyframe_insert('location', frame=f); lt.data.keyframe_insert('energy', frame=f)
    SWEEP.append(lt)
# red lamp + the outline device target; lamp stays red throughout
# ---- the wreck (2898-3510): police car front with a pulsing light bar, the officer's torch, the receipt on the passenger seat
PCAR = None
try:
    PCAR = AS.place(AS.glb('police', 4.8, 'x'), C_C, (CX + 4.7, -13.4, 0), (0, 0, 120), name='PoliceCar'); tint_mats(PCAR)
    show_ranges(PCAR, [(2898, 3510)])
except Exception as e: print('police', e)
# v205: a flashing red/blue roof bar on the police car (emissive blocks + lights), visible in the wreck shots
sc.frame_set(2898); vl.update()
_pm = ([PCAR] if (PCAR is not None and PCAR.type == 'MESH') else []) + [o_ for o_ in (PCAR.children_recursive if PCAR else []) if o_.type == 'MESH']
if _pm:
    _pts = [o_.matrix_world @ V(c) for o_ in _pm for c in o_.bound_box]
    PTOP = V(((min(p.x for p in _pts) + max(p.x for p in _pts)) / 2, (min(p.y for p in _pts) + max(p.y for p in _pts)) / 2, max(p.z for p in _pts)))
else: PTOP = V((CX + 4.7, -13.4, 1.5))
print('POLICE roof', [round(x, 2) for x in PTOP])
# police livery (white, blue band, dark glass, black tyres) by height on the car's own bounding box, POLICE on both sides
if PCAR is not None and PCAR.type == 'MESH':
    lv = bpy.data.materials.new('PoliceLivery'); lv.use_nodes = True; ntl = lv.node_tree; pbl = ntl.nodes['Principled BSDF']
    tcl = ntl.nodes.new('ShaderNodeTexCoord'); sxl = ntl.nodes.new('ShaderNodeSeparateXYZ'); ntl.links.new(tcl.outputs['Generated'], sxl.inputs[0])
    ramp = ntl.nodes.new('ShaderNodeValToRGB'); ntl.links.new(sxl.outputs['Z'], ramp.inputs['Fac']); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.02, 0.02, 0.02, 1)
    for pos_, hx in ((0.27, '#F2F2F0'), (0.38, '#1E4FD8'), (0.50, '#F2F2F0'), (0.62, '#14181E'), (0.90, '#F2F2F0')):
        e_ = cr.elements.new(pos_); e_.color = (*srgb(hx), 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (*srgb('#F2F2F0'), 1)
    ntl.links.new(ramp.outputs['Color'], pbl.inputs['Base Color']); pbl.inputs['Roughness'].default_value = 0.3; pbl.inputs['Coat Weight'].default_value = 0.4
    PCAR.data.materials.clear(); PCAR.data.materials.append(lv)
    Mp = PCAR.matrix_world.normalized()
    for sgn in (1, -1):
        cu = bpy.data.curves.new('PoliceSide%d' % sgn, 'FONT'); cu.body = 'POLICE'; cu.size = 0.32; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.002
        tx = bpy.data.objects.new('PoliceSide%d' % sgn, cu); C_C.objects.link(tx); tx.data.materials.append(mat_basic('PoliceSideBlue', '#123A9E', 0.4))
        side = Mp.to_3x3() @ V((0, sgn, 0)); fwdc = Mp.to_3x3() @ V((sgn * -1, 0, 0))
        zz = side.normalized(); xx = fwdc.normalized(); yy = zz.cross(xx)
        hw = 1.01
        tx.matrix_world = Matrix.Translation(PCAR.matrix_world.translation + side.normalized() * hw + V((0, 0, 0.62))) @ Matrix((xx, yy, zz)).transposed().to_4x4()
        show_ranges(tx, [(2898, 3510)])
LB = []
for k, col in enumerate(('#FF2A2A', '#2A5BFF')):
    em = emit_mat('LightBarM%d' % k, col, 0.0)
    off = V((math.cos(math.radians(120 + 90)), math.sin(math.radians(120 + 90)), 0)) * (0.28 * (k - 0.5) * 2)
    lbb = box('LightBarBlock%d' % k, PTOP + off * 1.6 + V((0, 0, 0.05)), (0.55, 0.55, 0.11), em, C_C); lbb.rotation_euler = (0, 0, math.radians(120 + 45)); show_ranges(lbb, [(2898, 3510)])
    lb = point('LightBar%d' % k, PTOP + off + V((0, 0, 0.25)), 0.0, col, 0.3, C_C)
    pbm = em.node_tree.nodes.get('Emission') or next((n_ for n_ in em.node_tree.nodes if n_.type in ('EMISSION', 'BSDF_PRINCIPLED')), None)
    for f in range(2898, 3511, 12):
        on = ((f // 12) % 2) == k
        lb.data.energy = 1200 if on else 40; lb.data.keyframe_insert('energy', frame=f)
        if pbm is not None:
            si = pbm.inputs['Strength'] if 'Strength' in pbm.inputs else pbm.inputs['Emission Strength']
            si.default_value = 40.0 if on else 1.5; si.keyframe_insert('default_value', frame=f)
    consts(lb.data); consts(em.node_tree); LB.append(lb)
TORCH = bpy.data.objects.new('Torch', None); C_P.objects.link(TORCH)
tb = lathe('TorchBody', [(0, 0), (0.016, 0), (0.016, 0.13), (0.022, 0.15), (0.022, 0.18), (0.0, 0.18)], mat_basic('TorchBlack', '#202226', 0.35, 0.5), C_P); tb.parent = TORCH
tl_ = lathe('TorchLens', [(0, 0.181), (0.02, 0.181), (0.0, 0.182)], emit_mat('TorchLens', '#FFF8E6', 30), C_P); tl_.parent = TORCH
tsp = bpy.data.lights.new('TorchBeam', 'SPOT'); tsp.energy = 0; tsp.spot_size = math.radians(24); tsp.spot_blend = 0.4; tsp.color = srgb('#FFF6E0')
tso = OBJ.new('TorchBeam', tsp); C_P.objects.link(tso); tso.parent = TORCH; tso.location = (0, 0, 0.19); tso.rotation_euler = (math.radians(180), 0, 0)
for f, e in ((1, 0), (2959, 0), (2960, 650)): tsp.energy = e; tsp.keyframe_insert('energy', frame=f)
consts(tsp)
# torch in his right fist: aim keyed toward the seat; left hand on the door frame (flat, no grip)
SEAT_P = V((CX + 1.17 + 0.76, -9.62, 0.47))
sc.frame_set(2898); vl.update()
RC2 = plane('ReceiptSeat', SEAT_P + V((0, 0, 0.004)), (0.078, 0.158), RC_MAT, C_C, rot=(0, 0, -14))
show_ranges(RC2, [(2898, 3510)])
# corner flutter: a bend on the receipt keyed with a small rotation wobble
for f in range(3100, 3201, 20):
    RC2.rotation_euler = (math.radians(1.5 * math.sin(f * 0.21)), math.radians(1.0 * math.cos(f * 0.17)), math.radians(-14 + 0.8 * math.sin(f * 0.13)))
    RC2.keyframe_insert('rotation_euler', frame=f)
# MAIN's car crumples AT THE IMPACT (2836-2841, director audit): lattice 4x7x3 over the body; the driver door is stove in
# (up to ~0.26 m), the front-left corner and the nose pushed back, the hood buckles
if CAR:
    lat_d = bpy.data.lattices.new('DentLat'); lat_d.points_u = 9; lat_d.points_v = 11; lat_d.points_w = 4
    lat_d.interpolation_type_u = lat_d.interpolation_type_v = lat_d.interpolation_type_w = 'KEY_LINEAR'
    LAT = OBJ.new('DentLat', lat_d); C_C.objects.link(LAT)
    sc.frame_set(2836); vl.update(); cb = [o_.matrix_world @ V(c) for o_ in CAR_MESHES for c in o_.bound_box]
    mn_ = V([min(p[i] for p in cb) for i in range(3)]); mx_ = V([max(p[i] for p in cb) for i in range(3)])
    NU, NV, NW = lat_d.points_u - 1, lat_d.points_v - 1, lat_d.points_w - 1     # API lattice coords run -(n-1)/2..(n-1)/2, not -0.5..0.5
    LAT.location = (mn_ + mx_) / 2; dims_ = mx_ - mn_ + V((0.04, 0.04, 0.04)); LAT.scale = (dims_.x / NU, dims_.y / NV, dims_.z / NW); vl.update()
    LAT.parent = CAR; LAT.matrix_parent_inverse = CAR.matrix_world.inverted()
    RD = random.Random(77)
    for pt in lat_d.points:
        c0_ = pt.co_deform; u, v, w_ = c0_[0] / NU, c0_[1] / NV, c0_[2] / NW; du = dv = dw = 0.0
        if u < -0.3:                                                     # driver side (two outer layers): the door stove in, creased
            door = max(0.0, 1.0 - abs(v + 0.02) / 0.25)
            du += (0.2 if u < -0.45 else 0.17) * door * (0.5 if w_ < -0.4 else 1.0 if w_ < 0.2 else 0.75) + door * RD.uniform(-0.03, 0.03)
            dw += door * RD.uniform(-0.03, 0.03)
        if v > 0.38:                                                     # nose: front-left driven back ~0.4 m, skewed, crumpled
            k_ = (v - 0.38) / 0.12
            dv -= (0.09 if u < -0.2 else 0.055 if u < 0.2 else 0.03) * k_ + RD.uniform(0.0, 0.02)
            dw += (0.11 if (w_ > 0.3 and v < 0.48) else -0.08 if w_ > 0.3 else 0.0) + RD.uniform(-0.09, 0.09) * k_
            du += RD.uniform(-0.07, 0.07) * k_ + (0.08 * k_ if u < -0.2 else 0.0)
            if u < -0.2 and w_ < 0.0: dw -= 0.12 * k_                     # front-left corner sags (bumper hangs, wheel broken)
        pt.co_deform = (c0_[0] + du * NU, c0_[1] + dv * NV, c0_[2] + dw * NW)
    for o_ in CAR_MESHES:
        md = o_.modifiers.new('Dent', 'LATTICE'); md.object = LAT
        for f_, v_ in ((1, 0.0), (2836, 0.0), (2839, 0.8), (2841, 1.0)): md.strength = v_; md.keyframe_insert('strength', frame=f_)
# steam from under the crumpled hood (wreck): soft volume puffs rising slowly
stm = bpy.data.materials.new('Steam'); stm.use_nodes = True; nt_ = stm.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
vs = nt_.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = 0.35; vs.inputs['Color'].default_value = (0.85, 0.86, 0.88, 1)
out_ = next(n_ for n_ in nt_.nodes if n_.type == 'OUTPUT_MATERIAL'); nt_.links.new(vs.outputs[0], out_.inputs['Volume'])
NOSE = V((CX + 2.2, -8.1, 0.95))   # the nose after the shove
for k in range(5):
    R_ = random.Random(500 + k)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8); pf = bpy.context.object; pf.name = 'Steam%d' % k
    pf.data.materials.append(stm); link_to(pf, C_C); pf.visible_shadow = False
    p0 = NOSE + V((R_.uniform(-0.4, 0.4), R_.uniform(-0.3, 0.2), 0.05 * k))
    for f, dz, sc_ in ((2898, 0.0, 0.18 + 0.04 * k), (3510, 0.9 + 0.2 * k, 0.45 + 0.08 * k)):
        key_tf(pf, f, loc=p0 + V((0.1 * k, 0.05, dz)), scale=(sc_, sc_, sc_ * 1.3))
    show_ranges(pf, [(2898, 3510)])
# ---- v204 wreck staging (director audit): receipt on the passenger cushion by the door, the officer's torch in his right fist,
# his GLOVED left hand picks the receipt up through the empty window (3205), he reads it (3236-3510)
sc.frame_set(2898); vl.update(); dg_ = bpy.context.evaluated_depsgraph_get()
RCX = V((CX + 1.93, -9.62, 1.20))
hit_, loc_, *_ = sc.ray_cast(dg_, RCX, V((0, 0, -1)), distance=1.0)
RCP = V((RCX.x, RCX.y, (loc_.z if hit_ else 0.50) + 0.004)); print('RECEIPT_SEAT_Z', round(RCP.z, 3), hit_)
RC2.location = RCP; RC2.keyframe_insert('location', frame=2898)
for f in range(3100, 3201, 20): RC2.location = RCP; RC2.keyframe_insert('location', frame=f)
RC2.location = RCP; RC2.keyframe_insert('location', frame=3204); RC2.keyframe_insert('rotation_euler', frame=3204)
# torch in his right fist (torch +Z along the hand bone +Y), visible only in the wreck
for o_ in [TORCH] + list(TORCH.children): show_ranges(o_, [(2898, 3510)])
attach(TORCH, sA.rig, 'RightHand', Matrix.Translation(V((0.0, 0.055, 0.02))) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation(V((0, 0, -0.08))))
for f, e in ((1, 0), (2897, 0), (2898, 650), (3035, 650), (3036, 160), (3235, 160), (3236, 120)): tsp.energy = e; tsp.keyframe_insert('energy', frame=f)
consts(tsp)
s.rest('L', 2897); s.rest('R', 2897)
for f in (2900, 2930, 2950, 2970, 3000, 3032):                      # walking along the passenger side, torch into the windows
    s.handL('R', f, (0.34, -0.14, 1.14), (0.35, 0.85, -0.35), (0, 0, -1), 1.0, 'low'); s.grip(f, 'R', 'fist')
s.rest('L', 2899)
def _aim(f, pc, tgt): s.hand('R', f, pc, (tgt - pc).normalized(), V((0, 0, -1)), 1.0, 'low'); s.grip(f, 'R', 'fist')
for f in (3033, 3100, 3160, 3235):                                   # torch beam on the receipt from above the window line
    pc = s.W(f, 0.30, -0.24, 1.42); _aim(f, pc, RCP)
s.hand('L', 3033, s.W(3033, 0.20, 0.25, 1.15), V((-0.3, 0, -1)), V((0, -1, 0)), 1.0, 'low'); s.grip(3033, 'L', 'relaxed')
s.hand('L', 3170, s.W(3170, 0.20, 0.25, 1.15), V((-0.3, 0, -1)), V((0, -1, 0)), 1.0, 'low')
s.hand('L', 3192, RCP + V((0.05, 0.0, 0.12)), V((-0.7, 0.0, -0.7)), V((0, 0, -1)), 1.0, 'low'); s.grip(3192, 'L', 'relaxed')
s.hand('L', 3205, RCP + V((0.035, 0.0, 0.035)), V((-0.7, 0.0, -0.7)), V((0, 0, -1)), 1.0, 'low'); s.grip(3205, 'L', 'pinch')
s.hand('L', 3222, RCP + V((0.14, 0.0, 0.26)), V((-0.4, 0.0, 0.2)), V((0, 0, -1)), 1.0, 'low')
s.hand('L', 3235, RCP + V((0.24, 0.0, 0.34)), V((0.0, 0.0, 1.0)), V((1, 0, 0)), 1.0, 'low')
for f, dz in ((3236, 0.0), (3330, 0.012), (3420, 0.02), (3510, 0.026)):   # reading: receipt held up at chest, torch on it
    s.handL('L', f, (0.32, 0.06, 1.34 + dz), (0.15, -0.15, 1.0), (-1, 0.0, 0.15), 1.0, 'low'); s.grip(f, 'L', 'pinch')   # in front of his eyes (his POV shot)
    s.handL('R', f, (0.22, -0.20, 1.08 + dz), (0.45, 0.55, 0.45), (0, 0, -1), 1.0, 'low'); s.grip(f, 'R', 'fist')
# the receipt rides in his left hand from the pickup: lying flat (relative pose at 3205) -> held up facing him (by 3240)
if not STAGE_ONLY:
    Mh0 = bone_w(sA.rig, 'LeftHand', 3205); rel_flat = Mh0.inverted() @ RC2.matrix_world
    Mh1 = bone_w(sA.rig, 'LeftHand', 3300)
    pos = Mh1.translation + V((0.012, -0.085, 0.05))      # held by its corner: the text and footer stay clear of his fingers
    R_ = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()              # cols: X->-Y, Y->+Z, Z->-X  (rows written below)
    R_ = Matrix(((0.0, 0.26, -0.966, 0.0), (-1.0, 0.0, 0.0, 0.0), (0.0, 0.966, 0.26, 0.0), (0.0, 0.0, 0.0, 1.0)))   # facing him, tilted back 15 deg
    rel_read = Mh1.inverted() @ (Matrix.Translation(pos) @ R_)
    lf, rf, sf = rel_flat.decompose(); lr, rr, sr = rel_read.decompose()
    for f in range(3205, 3511):
        t = min(1.0, max(0.0, (f - 3205) / 35.0)); t = t * t * (3 - 2 * t)
        rel = Matrix.LocRotScale(lf.lerp(lr, t), rf.slerp(rr, t), sf.lerp(sr, t))
        RC2.matrix_world = bone_w(sA.rig, 'LeftHand', f) @ rel
        RC2.keyframe_insert('location', frame=f); RC2.keyframe_insert('rotation_euler', frame=f); RC2.keyframe_insert('scale', frame=f)
# black nitrile gloves on the officer (hand faces of SECOND's body get a skin/glove mix keyed on at 2898; the party guest is bare-handed)
def glove_up(a, f_on):
    ob = a.bodyob; me = ob.data
    gi = {g.index for g in ob.vertex_groups if 'Hand' in g.name}
    wsum = [0.0] * len(me.vertices)
    for v_ in me.vertices:
        wsum[v_.index] = sum(g.weight for g in v_.groups if g.group in gi)
    done = {}
    for poly in me.polygons:
        if sum(wsum[i] for i in poly.vertices) / len(poly.vertices) < 0.5: continue
        src = ob.material_slots[poly.material_index].material
        if src is None: continue
        if src.name not in done:
            gm_ = src.copy(); gm_.name = src.name + '_Glove'; nt = gm_.node_tree
            out = next(n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'); lk = out.inputs['Surface'].links[0]
            gb = nt.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (0.012, 0.013, 0.016, 1)
            gb.inputs['Roughness'].default_value = 0.38
            mx_ = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lk.from_socket, mx_.inputs[1]); nt.links.new(gb.outputs[0], mx_.inputs[2])
            nt.links.new(mx_.outputs[0], out.inputs['Surface'])
            for f_, v_ in ((1, 0.0), (f_on - 1, 0.0), (f_on, 1.0)):
                mx_.inputs[0].default_value = v_; mx_.inputs[0].keyframe_insert('default_value', frame=f_)
            consts(nt)
            me.materials.append(gm_); done[src.name] = len(me.materials) - 1
        poly.material_index = done[src.name]
    print('GLOVES', a.name, sum(1 for p_ in me.polygons if ob.material_slots[p_.material_index].material.name.endswith('_Glove')))
glove_up(sA, 2898)
# ---- v205 (director final review): a REAL police uniform from 2898. The hoodie's hood is cut away (a uniform copy of the shirt mesh),
# a gold badge and black tie on the chest, a duty belt with buckle/pouches/holster, a chequered band and gold badge on the cap.
def _ray_hit(org, d):
    dg2 = bpy.context.evaluated_depsgraph_get(); h, l, n, i, ob, M = sc.ray_cast(dg2, org, d, distance=1.0)
    return (l, ob.name if ob else None) if h else (None, None)
sc.frame_set(2898); vl.update()
SH = bpy.data.objects.get('Second_Shirt')
if SH is not None:
    UNI = SH.copy(); UNI.data = SH.data.copy(); UNI.name = 'Second_Uniform'
    for c_ in SH.users_collection: c_.objects.link(UNI)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(UNI.data)
    hood = [f_ for f_ in bm.faces if sum(v_.co.z for v_ in f_.verts) / len(f_.verts) > 1.46]     # the whole hood: a crew-neck uniform jumper
    bmesh.ops.delete(bm, geom=hood, context='FACES'); bm.to_mesh(UNI.data); bm.free()
    print('UNIFORM hood faces removed', len(hood))
    if SH.animation_data: SH.animation_data_clear()
    show_ranges(SH, [(1, 2897)]); show_ranges(UNI, [(2898, 3510)])
def _bone_M(bn, f=2898): return bone_w(sA.rig, bn, f)
yaw_ = math.radians(sA.at(2898)[3]); FW = V((math.cos(yaw_), math.sin(yaw_), 0)); LF = V((-math.sin(yaw_), math.cos(yaw_), 0))
def _surface(center, dirv, back=0.5):
    for _ in range(3):
        l_, nm = _ray_hit(center + dirv * back, -dirv)
        if l_ is not None and nm and nm.startswith('Second'): return l_
        back -= 0.1
    return center + dirv * 0.14
def _place_on(ob, bn, pos, normal, upv):
    xx = upv.cross(normal).normalized(); zz = normal.normalized(); yy = zz.cross(xx)
    Mw = Matrix.Translation(pos) @ Matrix((xx, yy, zz)).transposed().to_4x4()
    attach(ob, sA.rig, bn, _bone_M(bn).inverted() @ Mw); show_ranges(ob, [(2898, 3510)])
gold = mat_basic('BadgeGold', '#D4AF37', 0.25, 1.0); blk_ = mat_basic('UniformBlack', '#0B0C0F', 0.45); silver = mat_basic('BuckleSilver', '#C9CCD0', 0.2, 1.0)
chest = _bone_M('Spine2').translation + V((0, 0, 0.05))
pb_ = _surface(chest + LF * 0.09, FW) + FW * 0.004
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.032, depth=0.004); BADGE = bpy.context.object; BADGE.name = 'PoliceBadge'
BADGE.scale = (0.85, 1.0, 1.0); BADGE.data.materials.append(gold); link_to(BADGE, C_P)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.012, depth=0.005); BST = bpy.context.object; BST.name = 'PoliceBadgeStar'
BST.data.materials.append(mat_basic('BadgeInner', '#1A2744', 0.4)); link_to(BST, C_P); BST.parent = BADGE; BST.location = (0, 0, 0.0012)
_place_on(BADGE, 'Spine2', pb_, FW, V((0, 0, 1)))
for o_ in (BST,): show_ranges(o_, [(2898, 3510)])
NT = None
pt_ = _surface(chest + V((0, 0, 0.02)), FW) + FW * 0.006
def _police_text(name, size, pos, normal):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = 'POLICE'; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0006
    ob = bpy.data.objects.new(name, cu); C_P.objects.link(ob); ob.data.materials.append(mat_basic('PoliceLetters', '#F4F4F0', 0.4, emit=0.3, emit_col='#FFFFFF'))
    _place_on(ob, 'Spine2', pos, normal, V((0, 0, 1))); return ob
_police_text('PoliceChest', 0.028, _surface(chest - LF * 0.085, FW) + FW * 0.004, FW)
_police_text('PoliceBack', 0.075, _surface(chest, -FW) - FW * 0.004, -FW)
# duty belt round the hips (extents from ray casts on the evaluated clothes)
hip = _bone_M('Hips').translation + V((0, 0, 0.03))
ext = {k: (_surface(hip, d) - hip).length for k, d in (('f', FW), ('b', -FW), ('l', LF), ('r', -LF))}
print('BELT extents', {k: round(v, 3) for k, v in ext.items()})
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=48, minor_segments=8); BELT = bpy.context.object; BELT.name = 'DutyBelt'
bm2 = bmesh.new(); bm2.from_mesh(BELT.data)
afb = (ext['f'] + ext['b']) / 2 + 0.012; alr = (ext['l'] + ext['r']) / 2 + 0.012; cfb = (ext['f'] - ext['b']) / 2
for v_ in bm2.verts:
    r_ = math.hypot(v_.co.x, v_.co.y); ang = math.atan2(v_.co.y, v_.co.x); rr = r_ - 1.0       # rr in [-0.03, 0.03]
    v_.co.x = math.cos(ang) * (afb + rr * 0.5) + cfb; v_.co.y = math.sin(ang) * (alr + rr * 0.5); v_.co.z = v_.co.z * 0.9
bm2.to_mesh(BELT.data); bm2.free(); BELT.data.materials.append(blk_); link_to(BELT, C_P)
_place_on(BELT, 'Hips', hip, V((0, 0, 1)), FW)       # local +X = forward, +Z up
BUCK = box('BeltBuckle', (afb + cfb + 0.012, 0, 0), (0.008, 0.05, 0.04), silver, C_P); BUCK.parent = BELT; show_ranges(BUCK, [(2898, 3510)])
for k_, ang in enumerate((60, 110, -70, -115)):
    a_ = math.radians(ang); px = math.cos(a_) * afb + cfb; py = math.sin(a_) * alr
    sz = (0.05, 0.07, 0.09) if k_ == 3 else (0.035, 0.06, 0.06)                      # the last one = holster
    pch = box('BeltPouch%d' % k_, (px * 1.08, py * 1.08, -0.02 if k_ == 3 else 0.0), sz, blk_, C_P); pch.parent = BELT
    pch.rotation_euler = (0, 0, a_); show_ranges(pch, [(2898, 3510)])
# light-blue shirt collar at the jumper's neckline (closes the neck), dark uniform trousers + boots from 2898
nk = _bone_M('Neck').translation
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.11, radius2=0.058, depth=0.08, end_fill_type='NOTHING'); COL = bpy.context.object; COL.name = 'ShirtCollar'
cm_ = mat_basic('UniformNeck', '#1A2744', 0.7); COL.data.materials.append(cm_); link_to(COL, C_P)   # navy high neck (matches the jumper)
sol = COL.modifiers.new('Th', 'SOLIDIFY'); sol.thickness = 0.006
_place_on(COL, 'Neck', nk + V((0, 0, 0.008)), V((0, 0, 1)), FW)   # neckline (~1.45) up the neck
def _dark_after(mname, hexc, f_on):
    m_ = bpy.data.materials.get(mname)
    if m_ is None: print('no', mname); return
    nt = m_.node_tree; out = next(n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'); lk = out.inputs['Surface'].links[0]
    gb = nt.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (*srgb(hexc), 1); gb.inputs['Roughness'].default_value = 0.55
    mx_ = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lk.from_socket, mx_.inputs[1]); nt.links.new(gb.outputs[0], mx_.inputs[2]); nt.links.new(mx_.outputs[0], out.inputs['Surface'])
    for f_, v_ in ((1, 0.0), (f_on - 1, 0.0), (f_on, 1.0)):
        mx_.inputs[0].default_value = v_; mx_.inputs[0].keyframe_insert('default_value', frame=f_)
    consts(nt)
_dark_after('Second_Footwear', '#0C0D10', 2898)        # black boots
_dark_after('Second_Trousers', '#161C2B', 2898)        # navy uniform trousers
# the cap: chequered band (police) + gold cap badge
ckm = bpy.data.materials.new('CapChequer'); ckm.use_nodes = True; ntc = ckm.node_tree; pbc = ntc.nodes['Principled BSDF']
ch_ = ntc.nodes.new('ShaderNodeTexChecker'); ch_.inputs['Scale'].default_value = 40.0
ch_.inputs['Color1'].default_value = (0.9, 0.9, 0.9, 1); ch_.inputs['Color2'].default_value = (0.01, 0.01, 0.012, 1)
tcc = ntc.nodes.new('ShaderNodeTexCoord'); ntc.links.new(tcc.outputs['Object'], ch_.inputs['Vector']); ntc.links.new(ch_.outputs['Color'], pbc.inputs['Base Color'])
bd_.data.materials.clear(); bd_.data.materials.append(ckm)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.018, depth=0.003); CB = bpy.context.object; CB.name = 'CapBadge'
CB.data.materials.append(gold); link_to(CB, C_P); CB.parent = cap; CB.location = (0.101, 0, 0.05); CB.rotation_euler = (0, math.radians(90), 0)
show_ranges(CB, [(2898, 3510)])
# safety-glass shards: on the road along the stove-in door and the nose, on the driver seat and the passenger cushion (from 2836)
shm = mat_basic('GlassShard', '#DDF4FF', 0.04); _pb = shm.node_tree.nodes['Principled BSDF']
_pb.inputs['Transmission Weight'].default_value = 0.85; _pb.inputs['IOR'].default_value = 1.52
SH_ZONES = [((CX + 0.2, CX + 0.65), (-11.0, -8.4), 0.012, 70), ((CX + 0.6, CX + 2.6), (-7.55, -6.6), 0.012, 50),
            ((CX + 0.9, CX + 1.45), (-10.1, -9.5), None, 18), ((CX + 2.55, CX + 3.4), (-10.3, -8.9), 0.012, 30)]
SHARDS = []
for zi, ((x0, x1), (y0, y1), zfix, n) in enumerate(SH_ZONES):
    for k in range(n):
        R_ = random.Random(900 + 100 * zi + k)
        bpy.ops.mesh.primitive_cube_add(size=1); g = bpy.context.object; g.name = 'Shard%d_%d' % (zi, k)
        g.scale = (R_.uniform(0.006, 0.016), R_.uniform(0.006, 0.014), 0.003); g.data.materials.append(shm); link_to(g, C_C)
        x, y = R_.uniform(x0, x1), R_.uniform(y0, y1)
        if zfix is None:
            h_, l_, *_ = sc.ray_cast(dg_, V((x, y, 1.2)), V((0, 0, -1)), distance=1.0); z = (l_.z if h_ else 0.5) + 0.003
        else: z = 0.004
        g.location = (x, y, z); g.rotation_euler = (R_.uniform(-0.2, 0.2), R_.uniform(-0.2, 0.2), R_.uniform(0, 6.28))
        show_ranges(g, [(2845, 3510)]); SHARDS.append(g)
for o_ in CAR_MESHES:
    if o_.name.startswith('Object_51'): show_ranges(o_, [(1, 2835)])      # side glass shatters at the impact
# actors exist only in their own scenes (sets are 40 m apart; a hidden room would leave its actors standing in the open)
def _hide_actor(a, ranges):
    for o_ in a.rig.children_recursive:
        if o_.type == 'MESH' and not o_.hide_render:
            show_ranges(o_, ranges)
# story-order rule (Dec 28): nobody on screen before the VO introduces them. WOMAN (soup woman) from "until the woman" (VO 505 =
# prov 677; she is off frame at the switch), the chef from the reframe on "and the chef" (prov 242), the red Volvo from "another car"
# (VO 2170 = prov 2727, while the camera looks forward at the light).
_hide_actor(wA, [(677, 2582)])
_hide_actor(sA, [(1, 2582), (2898, 3510)])
_hide_actor(oA, [(242, 1366)])
if VOLVO is not None:
    for o_ in [VCTL] + list(VCTL.children_recursive):
        if not o_.hide_render: show_ranges(o_, [(2727, 3510)])
print('PERF_DONE')
