"""PillSkier v201, stage 2: the film. blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR OUT.blend
Builds MAIN (skier), the squad / enemy / rescuer clones, props, FX, devices, the day-night sky, the beats (VO frames) and the camera."""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from char import *
from skier import *
from anim import *
import props

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = A[0], A[1], A[2]
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
FEND = 2820
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.frame_start, sc.frame_end = 1, FEND
rnd = random.Random(30)
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_PR = coll('PROPS')
crate = bpy.data.objects['Crate']
# the forest ground overlaps the camp ground (both flat at z=0 in front of the crate): drop it 4 mm there, so the two never z-fight
_gb = bpy.data.objects['Ground_B']
for _v in _gb.data.vertices:
    if _v.co.x + _gb.location.x < 40: _v.co.z -= 0.004
TOP = crate['top_z']
# painted olive plates on the crate's back and side faces too (the asset texture carries printed letters; no readable text allowed)
_pn = bpy.data.objects['StencilPanel']
for _nm, _loc, _rz, _sc in (('PanelBack', (crate['back_x'] - 0.006, 0.0, 0.42), math.radians(-90), (1.70, 0.62, 1)),
                            ('PanelSideL', (0.81, crate['half_y'] + 0.006, 0.42), math.radians(180), (0.78, 0.62, 1)),
                            ('PanelSideR', (0.81, -crate['half_y'] - 0.006, 0.42), 0.0, (0.78, 0.62, 1))):
    _o = _pn.copy(); _o.name = _nm; _pn.users_collection[0].objects.link(_o)
    _o.location = _loc; _o.rotation_euler = (math.radians(90), 0, _rz); _o.scale = _sc
# v205: no logo on the crate; the front plate grows to cover the asset's printed letters like the back plate
_pn.location = (_pn.location.x, 0.0, 0.42); _pn.scale = (1.70, 0.62, 1)

# ======================= MAIN =======================
S = build_main(RIG, AS, C_CH)
root, rig, body = S['root'], S['rig'], S['body']
glove_R = bpy.data.materials['Main_Skin'].node_tree.nodes['GloveR'].outputs[0]

# ---------- set phases: A camp f1-908, B forest f909-2156, C field f2157-
VB = 5.0                      # m/s on the forest run
def rxB(f): return 60.0 + (f - 909) * VB / 60.0
CC = Vector((0, -400, 0))
MINE = CC + Vector((0.06, -0.13, 0))
def rxC(f):
    """field approach: decelerates to a stop with the right binding over the mine at f2196"""
    if f >= 2196: return MINE.x - 0.06
    t = (2196 - f) / 39.0     # 0 at stop, 1 at f2157
    return MINE.x - 0.06 - 9.0 * (t ** 1.6)
def RB(f, dx, dy, dz): return Vector((rxB(f) + dx, dy, dz))
def RC(f, dx, dy, dz): return Vector((rxC(f) + dx, CC.y + dy, dz))

# root keys (CONSTANT jumps at set changes, linear inside)
key_root(S, 1, (0, 0, 0))
key_root(S, 908, (0, 0, 0))
for f in range(909, 2157, 12):
    key_root(S, f, (rxB(f), 0, 0))
key_root(S, 2156, (rxB(2156), 0, 0))
for f in list(range(2157, 2197, 3)) + [2196]:
    key_root(S, f, (rxC(f), CC.y, 0))
key_root(S, 2209, (rxC(2209), CC.y, 0))
# blast: thrown back onto his back (head toward -X), lands f2242, small bounce, settles
LY = Vector((MINE.x - 1.75, CC.y, 0.12))
key_root(S, 2215, (rxC(2209) - 0.35, CC.y, 0.35), pitch=-28)
key_root(S, 2228, (rxC(2209) - 1.2, CC.y, 0.55), pitch=-70)
key_root(S, 2242, LY, pitch=-90)
key_root(S, 2248, LY + Vector((0, 0, 0.05)), pitch=-88)
key_root(S, 2256, LY, pitch=-90)
key_root(S, FEND, LY, pitch=-90)
ad = root.animation_data.action
for fc in iter_fcurves(ad):
    for k in fc.keyframe_points:
        fr = k.co.x
        k.interpolation = 'CONSTANT' if fr in (908, 2156) else ('BEZIER' if fr >= 2209 else 'LINEAR')

# ---------- free poles (camp: planted in the snow), hand poles hidden at camp and after the blast
def pole_static(name, loc, rot):
    p = props.ski_pole(name, C_PR); p.location = loc; p.rotation_euler = rot; return p
PL_A = [pole_static('PoleA_L', (-0.55, 0.85, 1.30), (0, math.radians(86), math.radians(8))),
        pole_static('PoleA_R', (-0.70, 0.62, 1.30), (0, math.radians(84), math.radians(-6)))]
def hier(o): return [o] + [c for c in o.children_recursive]
def key_vis(objs, f, hidden):
    for o in objs:
        for x in hier(o): key_hide(x, f, hidden)
for s_ in ('L', 'R'):
    key_vis([S['poles'][s_]], 1, True); key_vis([S['poles'][s_]], 909, False); key_vis([S['poles'][s_]], 2209, True)
    key_vis([S['skis'][s_]], 1, True); key_vis([S['skis'][s_]], 909, False); key_vis([S['skis'][s_]], 2209, True)
key_vis(PL_A, 1, False); key_vis(PL_A, 909, True)
# skis lying beside him at camp (ready, in shot when the camera tilts to his boots)
SKI_A = []
for k, y in enumerate((-0.62, -0.78)):
    s_ = props.ski('SkiA_%d' % k, C_PR); s_.location = (-0.25 + 0.05 * k, y, 0.012); s_.rotation_euler = (0, 0, math.radians(2 - 4 * k)); SKI_A.append(s_)
key_vis(SKI_A, 1, False); key_vis(SKI_A, 909, True)
# after the blast: one ski snapped, poles and the rucksack in the snow
SKI_C = []
for nm, loc, rz, ry in (('SkiC_whole', MINE + Vector((-2.6, 0.9, 0.012)), 25, 0), ('SkiC_front', MINE + Vector((-0.9, -1.4, 0.02)), -40, 0),
                        ('SkiC_back', MINE + Vector((-3.4, -0.7, 0.03)), 70, 6)):
    s_ = props.ski(nm, C_PR); s_.location = loc; s_.rotation_euler = (0, math.radians(ry), math.radians(rz)); SKI_C.append(s_)
# snap the two halves: boolean-free, scale the halves along X
SKI_C[1].scale = (0.5, 1, 1); SKI_C[2].scale = (0.45, 1, 1)
PL_C = [pole_static('PoleC_a', MINE + Vector((-2.1, -1.0, 0.015)), (0, math.radians(-1), math.radians(150))),
        pole_static('PoleC_b', MINE + Vector((-3.6, 0.6, 0.015)), (0, math.radians(-1), math.radians(60)))]
key_vis(SKI_C + PL_C, 1, True); key_vis(SKI_C + PL_C, 2209, False)
pack = S['pack']; key_vis([pack], 2209, True)

# ======================= PROPS: tin, tablets =======================
tin, lid = props.pill_tin(C_PR)
TIN_A = Vector((0.40, -0.13, TOP))
tin.location = TIN_A; tin.rotation_euler = (0, 0, math.radians(-15))
TME = props.tablet_mesh()
bed = props.tablet_bed(tin, C_PR, TME)
# lid flips open (finger flick) f8 -> f20, hinge at the back
lid.rotation_euler = (0, 0, 0); lid.keyframe_insert('rotation_euler', frame=7)
lid.rotation_euler = (0, math.radians(-118), 0); lid.keyframe_insert('rotation_euler', frame=19)
lid.rotation_euler = (0, math.radians(-108), 0); lid.keyframe_insert('rotation_euler', frame=24)
# the tin again in the snow beside him (callback, f2327+)
tin2, lid2 = props.pill_tin(C_PR); tin2.name = 'PillTin_snow'
tin2.location = LY + Vector((-0.95, -0.55, -0.115)); tin2.rotation_euler = (math.radians(12), math.radians(-8), math.radians(40))
lid2.rotation_euler = (0, math.radians(-100), 0)
for k in range(9):
    t_ = bpy.data.objects.new('SnowTablet', TME); C_PR.objects.link(t_); t_.parent = tin2
    t_.location = (0.06 + 0.012 * k, 0.02 * math.sin(k * 2.1), 0.002); t_.rotation_euler = (math.radians(80 * (k % 2)), 0, k)
key_vis([tin2], 1, True); key_vis([tin2], 2209, False)
key_vis([tin], 909, True)

# ======================= CAMP ACTING (A) =======================
P_R = Vector((0.30, -0.75, 0.95)); P_L = Vector((0.30, 0.75, 0.95))
def M_from(xdir, ydir):
    x = xdir.normalized(); y = (ydir - ydir.dot(x) * x).normalized(); z = x.cross(y); return Matrix((x, y, z)).transposed()
def rhand(f, wrist, xdir, ydir, pole=None, infl=1.0):
    key_hand_free(S, 'R', f, wrist, M_from(xdir, ydir), pole or P_R, infl)
def lhand(f, wrist, xdir, ydir, pole=None, infl=1.0):
    key_hand_free(S, 'L', f, wrist, M_from(xdir, ydir), pole or P_L, infl)
# L gloved hand rests on the crate top, palm down (hand local -Z = palm for R; +Z = palm for L)
LREST = Vector((0.40, 0.30, TOP + 0.035))
def l_on_crate(f): lhand(f, LREST, Vector((0, -1, 0)), Vector((1, 0, -0.05)))
# R bare hand over the tin; fingers forward-down (hand Y), palm down: R palm normal = -Z  -> z up => x = y cross z
def r_over(f, p, pitch=0.35):
    y = Vector((1, 0, -pitch)).normalized(); z = Vector((0, 0, 1)); x = y.cross(z)
    rhand(f, p, x, y)
key_spine(rig, 1, 22, head_pitch=14)
for f in (1, 60, 160, 330, 470, 610):
    l_on_crate(f)
grip(rig, 1, 'L', 'flat'); grip(rig, 1, 'R', 'relaxed')
# b1: the index flicks the lid open (f1-24), hand withdraws a little
r_over(1, TIN_A + Vector((0.02, 0.0, 0.11)), 0.6); grip(rig, 1, 'R', 'claw')
r_over(8, TIN_A + Vector((0.035, 0.0, 0.085)), 0.75)
r_over(19, TIN_A + Vector((-0.02, 0.0, 0.16)), 0.4); grip(rig, 20, 'R', 'relaxed')
r_over(60, TIN_A + Vector((-0.06, -0.02, 0.15)), 0.35)
# b2-b4: hand rests by the tin, small fidgets (tap at f190)
r_over(150, TIN_A + Vector((-0.07, -0.03, 0.12)), 0.3)
r_over(185, TIN_A + Vector((-0.05, -0.02, 0.10)), 0.45); r_over(196, TIN_A + Vector((-0.06, -0.03, 0.12)), 0.35)
key_spine(rig, 84, 18, head_pitch=4); key_spine(rig, 130, 16, head_pitch=-6, head_yaw=-6)
key_spine(rig, 159, 22, head_pitch=14); key_spine(rig, 210, 14, head_pitch=-2, head_yaw=8)
key_spine(rig, 258, 12, head_pitch=-8, head_yaw=0)
# b5 keep moving: he straightens, stamps L-R-L (camera on the boots); hands rise to the crate edge
key_spine(rig, 278, 8); r_over(280, Vector((0.36, -0.28, TOP + 0.05)), 0.0)
FTL, FTR = S['FT']['L'][0], S['FT']['R'][0]
L0, R0 = FTL.location.copy(), FTR.location.copy()
for o, v in ((FTL, L0), (FTR, R0)):
    o.location = v; o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=280)
for fs, o, v in ((286, FTL, L0), (300, FTR, R0), (314, FTL, L0), (328, FTR, R0)):
    o.location = v + Vector((0, 0, 0.09)); o.keyframe_insert('location', frame=fs - 5)
    o.location = v; o.keyframe_insert('location', frame=fs); o.keyframe_insert('location', frame=fs + 6)
key_spine(rig, 330, 16, head_pitch=8, head_yaw=-4)
r_over(340, Vector((0.36, -0.26, TOP + 0.06)), 0.0)
# b7: reach into the tin (fingertips into the tablet bed from above), b8: single pill pinch, lift
key_spine(rig, 368, 24, head_pitch=16)
r_over(372, TIN_A + Vector((-0.03, 0.0, 0.20)), 1.2)
grip(rig, 380, 'R', 'cup'); grip(rig, 410, 'R', 'cup'); grip(rig, 455, 'R', 'pinch')
r_over(415, TIN_A + Vector((-0.02, 0.0, 0.195)), 3.0)      # hand above the opening, fingers pointing down into it (clear of the rim and the open lid)
r_over(450, TIN_A + Vector((-0.02, 0.0, 0.190)), 3.0)
r_over(470, TIN_A + Vector((-0.02, 0.0, 0.200)), 2.8)
r_over(520, TIN_A + Vector((-0.05, 0.0, 0.20)), 0.9)
r_over(560, TIN_A + Vector((-0.06, 0.0, 0.26)), 0.7)
# b9-b10: the hand turns palm-up toward the camera (+X, low), fingers spread -> 30 tablets stuck
PALM = TIN_A + Vector((0.06, -0.06, 0.30))
def r_palm_up(f, p, tilt=0.25):
    # palm (-Z) faces up + toward the camera: z points down-back; fingers forward
    y = Vector((1, 0.05, 0.15)).normalized(); z = Vector((-tilt, 0, -1)).normalized(); x = y.cross(z)
    rhand(f, p, x, y)
r_palm_up(600, PALM + Vector((-0.04, 0, -0.02)), 0.1); grip(rig, 590, 'R', 'claw'); grip(rig, 612, 'R', 'palm')
r_palm_up(640, PALM, 0.75); r_palm_up(700, PALM + Vector((0.01, 0.01, 0.01)), 0.8); r_palm_up(745, PALM + Vector((-0.01, 0, 0.02)), 0.6)
key_spine(rig, 600, 12, head_pitch=10); key_spine(rig, 700, 6, head_pitch=-4); key_spine(rig, 745, 6, head_pitch=-6)
# b11: palm to the mouth (profile), head tips back, gulp, hand away
MOUTH_REST = Vector((0.125, 0.0, 1.555))
key_spine(rig, 770, 4, head_pitch=-2); key_spine(rig, 784, 0, head_pitch=-24); key_spine(rig, 806, 0, head_pitch=-26)
def mouth_w(fr):
    sc.frame_set(fr); vl.update()
    pb = rig.pose.bones['mixamorig:Head']; b_ = rig.data.bones['mixamorig:Head']
    return rig.matrix_world @ (pb.matrix @ (b_.matrix_local.inverted() @ MOUTH_REST.to_4d())).to_3d()
def r_to_mouth(fr, off):
    # palm (-Z) faces his lips (-X), fingers point across the mouth toward his left (+Y), wrist on his right
    y = Vector((0.1, 1.0, 0.25)).normalized(); z = Vector((1.0, 0.0, 0.05)).normalized(); x = y.cross(z)
    rhand(fr, mouth_w(fr) + off, x, y, Vector((0.1, -0.8, 1.2)))
r_to_mouth(768, Vector((0.16, -0.16, -0.14)))
r_to_mouth(782, Vector((0.035, -0.085, 0.0)))     # palm ~3 cm short of the lips (the profile hides the gap)
r_to_mouth(800, Vector((0.035, -0.085, 0.005)))
r_over(830, Vector((0.33, -0.30, TOP + 0.10)), 0.1); grip(rig, 826, 'R', 'relaxed')
key_spine(rig, 830, 6, head_pitch=0); key_spine(rig, 866, 10, head_pitch=4)
r_over(905, Vector((0.33, -0.30, TOP + 0.06)), 0.0)
# IK influence off from the forest start (skiing keys take over at 909)
# glove on the R hand from the forest on (he pulled it on during the whip)
_skin_nt = bpy.data.materials['Main_Skin'].node_tree
glove_R.default_value = 0.0; _skin_nt.keyframe_insert('nodes["GloveR"].outputs[0].default_value', frame=1); _skin_nt.keyframe_insert('nodes["GloveR"].outputs[0].default_value', frame=908)
glove_R.default_value = 1.0; _skin_nt.keyframe_insert('nodes["GloveR"].outputs[0].default_value', frame=909)
for fc in iter_fcurves(bpy.data.materials['Main_Skin'].node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# 30 tablets stuck to the palm: placed on the evaluated palm surface at f640, then bone-parented to the R hand
def palm_tablets(fref=640, n=30):
    sc.frame_set(fref); vl.update()
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg); me = be.to_mesh()
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([be.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    be.to_mesh_clear()
    pb = rig.pose.bones['mixamorig:RightHand']; M = rig.matrix_world @ pb.matrix
    R3 = M.to_3x3().normalized()
    out = []; tries = 0; r2 = random.Random(7)
    while len(out) < n and tries < 400:
        tries += 1
        lx = r2.uniform(-0.038, 0.040); ly = r2.uniform(0.015, 0.125)
        o = M @ Vector((lx, ly, -0.09)); d = (R3 @ Vector((0, 0, 1))).normalized()
        hit = bvh.ray_cast(o, d, 0.15)
        if hit[0] is None: continue
        p = hit[0] - d * 0.0016
        if any((p - q).length < 0.0085 for q, _ in out): continue
        out.append((p, hit[1]))
    tabs = []
    for p, nrm in out:
        t_ = bpy.data.objects.new('PalmTablet', TME); C_PR.objects.link(t_)
        q = Vector((0, 0, 1)).rotation_difference(-nrm.normalized() if nrm.dot(R3 @ Vector((0, 0, 1))) > 0 else nrm.normalized())
        t_.matrix_world = Matrix.Translation(p) @ (q.to_matrix().to_4x4() @ Matrix.Rotation(r2.uniform(-0.4, 0.4), 4, 'X'))
        mw = t_.matrix_world.copy()
        t_.parent = rig; t_.parent_type = 'BONE'; t_.parent_bone = 'mixamorig:RightHand'
        vl.update(); t_.matrix_world = mw
        tabs.append(t_)
    print('PALM_TABLETS', len(tabs))
    return tabs
PT = palm_tablets()
for t_ in PT: key_hide(t_, 1, True); key_hide(t_, 566, False); key_hide(t_, 783, True)
# single pinched tablet (b8) between thumb and index
pinch_t = bpy.data.objects.new('PinchTablet', TME); C_PR.objects.link(pinch_t)
sc.frame_set(470); vl.update()
pbI = rig.pose.bones['mixamorig:RightHandIndex3']; pbT = rig.pose.bones['mixamorig:RightHandThumb3']
tipI = rig.matrix_world @ pbI.tail; tipT = rig.matrix_world @ pbT.tail
pinch_t.location = (tipI + tipT) / 2; pinch_t.rotation_euler = (0, math.radians(90), 0)
mw = pinch_t.matrix_world.copy(); pinch_t.parent = rig; pinch_t.parent_type = 'BONE'; pinch_t.parent_bone = 'mixamorig:RightHandIndex3'
vl.update(); pinch_t.matrix_world = mw
key_hide(pinch_t, 1, True); key_hide(pinch_t, 452, False); key_hide(pinch_t, 566, True)
print('PINCH gap', (tipI - tipT).length)

# ======================= FOREST: skiing (B) and field approach (C) =======================
for s_ in ('L', 'R'):
    T_ = S['T'][s_]
double_pole(S, 909, 1810, 40, 909)
# b23-b24 night run: longer, steadier strokes
double_pole(S, 1812, 2150, 44, 1812)
# field approach: two strokes then glide upright to a stop on the mine
double_pole(S, 2157, 2180, 40, 2157)
stand_poles(S, 2192, lean=6)
# head looks over the shoulder on "leading his unit" (b15) and down at the ski on the mine (b26)
def look(f, yaw, pitch=0.0, lean=None):
    pass
# feet: parallel glide (rest) after camp
for o, v in ((FTL, L0), (FTR, R0)):
    o.location = v; o.keyframe_insert('location', frame=908)
# field: right foot presses the mine (slight weight shift), f2188-2196
FTR.location = R0 + Vector((0, 0, 0.0)); FTR.keyframe_insert('location', frame=2186)
FTR.location = R0 + Vector((0, 0, -0.012)); FTR.keyframe_insert('location', frame=2194)

# ---------- lying (C): IK off (rest arms at his sides), head turns, later the R hand rises to the rescuer
for s_ in ('L', 'R'):
    tgt, po, ik, cr = S['T'][s_]
    for f, v in ((2208, None), (2212, 0.0)):
        if v is None: ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
        else:
            ik.influence = v; cr.influence = v; ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
key_pose(rig, 2212, {'LeftArm': (0, 0, -10), 'RightArm': (0, 0, 10)})
key_pose(rig, 2228, {'LeftArm': (10, 0, -25), 'RightArm': (10, 0, 25)})      # arms lift in front during the fall (never flung sideways)
key_pose(rig, 2250, {'LeftArm': (0, 0, -8), 'RightArm': (0, 0, 8)})
key_spine(rig, 2209, 6); key_spine(rig, 2222, 24, head_pitch=10); key_spine(rig, 2244, 0, head_pitch=-6, head_yaw=-10)
# v205 director audit: the lying beat acts (breathing rhythm in the chest, two pain winces, head searching, then looking up at the sky)
# v206 director: no hold over 2 s without action: the head turns wider (searching left/right), a pain wince about every second
# (chest curls, head presses back, both hands clench into fists and claw the snow), breathing deeper
_HD = [(2256, 0, -6, -10), (2290, 4, 6, -24), (2330, 0, 0, 14), (2380, 2, 4, -22), (2440, 0, 2, 18), (2480, 4, 6, -20), (2520, 8, 14, -6),
       (2560, 6, 4, 16), (2600, 10, -6, 0), (2680, 10, -10, 4)]
_WINCE = [(2296, 12, 7), (2345, 10, 6), (2391, 14, 8), (2452, 11, 6), (2500, 12, 7), (2548, 9, 5), (2590, 8, 5)]   # (frame, extra curl, extra head pitch)
def _lerp_hd(f):
    for a, b in zip(_HD, _HD[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t)
            return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return list(_HD[-1][1:])
for f in range(2262, 2717, 6):
    ln, hp, hy = _lerp_hd(f)
    ln += 3.6 * math.sin(2 * math.pi * (f - 2262) / 54.0)          # ~1.1 breaths per second, laboured
    for wf, wl, wh in _WINCE:
        w = max(0.0, 1 - abs(f - wf) / 14.0); ln += wl * w; hp += wh * w; hy += 4 * w * math.sin(f * 0.9)
    key_spine(rig, f, ln, head_pitch=hp, head_yaw=hy)
grip(rig, 2212, 'L', 'relaxed'); grip(rig, 2212, 'R', 'relaxed')
for wf, wl, wh in _WINCE:       # v206: the hands clench and claw at each wince
    for sd in ('L', 'R'):
        grip(rig, wf - 10, sd, 'relaxed'); grip(rig, wf - 2, sd, 'fist'); grip(rig, wf + 10, sd, 'claw'); grip(rig, wf + 22, sd, 'relaxed')
    key_pose(rig, wf - 10, {'LeftArm': (0, 0, -8), 'RightArm': (0, 0, 8)})
    key_pose(rig, wf, {'LeftArm': (8, 0, -16), 'RightArm': (8, 0, 16), 'LeftForeArm': (0, 0, -18), 'RightForeArm': (0, 0, 18)})
    key_pose(rig, wf + 22, {'LeftArm': (0, 0, -8), 'RightArm': (0, 0, 8), 'LeftForeArm': (0, 0, 0), 'RightForeArm': (0, 0, 0)})
for o in (FTL, FTR):
    o.keyframe_insert('location', frame=2208)
rig.location = (0, 0, 0); rig.keyframe_insert('location', frame=2212)

# (v205: the old rescue reach is replaced by the walk to the plane in ending.py)
def to_local(f, w):
    return root_world(S, f).inverted() @ w

# ======================= FACE =======================
FB = [
    (1, 'focus', 6), (40, 'careful', 10), (84, 'tired', 10), (95, 'yawn', 14), (130, 'heavy', 10), (150, 'tired', 8),
    (162, 'curious', 8), (190, 'puzzled', 8), (212, 'heavy', 10), (232, 'tired', 12), (254, 'awake', 5), (272, 'wired', 8),
    (282, 'determined', 8), (300, 'focus', 8), (318, 'determined', 8), (334, 'curious', 8), (350, 'focus', 8),
    (370, 'focus', 8), (400, 'careful', 8), (430, 'focus', 8), (455, 'careful', 8), (480, 'focus', 8), (505, 'careful', 8),
    (530, 'curious', 8), (566, 'puzzled', 8), (590, 'curious', 8), (612, 'puzzled', 6), (640, 'bug_eyes', 6), (676, 'shrug', 10),
    (698, 'bug_eyes', 5), (722, 'shrug', 8), (742, 'determined', 8), (768, 'gulp', 6), (786, 'gulp', 4), (800, 'exhale', 10),
    (824, 'stare', 8), (846, 'wired', 8), (866, 'stare', 4), (874, 'bug_eyes', 4), (892, 'awake', 6),
    (909, 'determined', 8), (935, 'grin', 8), (962, 'determined', 8), (990, 'clench', 8), (1015, 'wired', 8), (1043, 'grin', 8),
    (1066, 'manic', 8), (1090, 'grin', 8), (1115, 'determined', 8), (1150, 'wired', 8), (1180, 'grin', 8),
    (1201, 'clench', 6), (1222, 'breath', 5), (1236, 'bug_eyes', 4), (1248, 'clench', 4), (1258, 'manic', 4), (1270, 'bug_eyes', 4), (1280, 'breath', 5),   # v205: the drug's effect acted (no chest badge)
    (1290, 'manic', 6), (1325, 'grin', 8), (1340, 'wired', 8), (1360, 'determined', 8), (1390, 'wired', 8), (1415, 'breath', 8),
    (1440, 'grin', 8), (1470, 'determined', 8), (1500, 'breath', 8), (1530, 'determined', 8), (1560, 'wired', 8),
    (1590, 'determined', 8), (1620, 'grin', 8), (1650, 'breath', 8), (1680, 'wired', 8), (1710, 'determined', 8),
    (1740, 'breath', 8), (1770, 'stare', 8), (1800, 'determined', 8), (1830, 'wired', 8), (1858, 'breath', 8),
    (1885, 'stare', 8), (1912, 'wired', 8), (1940, 'stare', 8), (1965, 'breath', 8), (1990, 'grin', 8), (2020, 'exhausted', 10),
    (2050, 'stare', 8), (2080, 'exhausted', 8), (2110, 'breath', 8), (2140, 'stare', 8), (2160, 'exhausted', 8),
    (2185, 'curious', 6), (2200, 'stare', 4), (2209, 'pain_peak', 4), (2230, 'pain_peak', 6), (2252, 'pain', 8), (2275, 'pain_peak', 8),
    (2296, 'pain_peak', 4), (2310, 'pain', 8), (2327, 'stare', 8), (2345, 'pain_peak', 4), (2358, 'fight_sleep', 8), (2372, 'stare', 8), (2391, 'pain_peak', 4), (2405, 'pain', 8), (2418, 'fight_sleep', 8),
    (2440, 'weary', 8), (2452, 'pain_peak', 4), (2468, 'weary_fight', 6), (2484, 'weary', 6), (2500, 'pain_peak', 4), (2514, 'weary_fight', 8), (2530, 'listen', 8), (2548, 'pain_peak', 4),
    (2562, 'listen', 8), (2590, 'pain_peak', 4), (2604, 'stare', 8), (2630, 'hope', 8), (2660, 'listen', 6), (2685, 'hope', 8), (2705, 'relief', 8), (2722, 'pain', 6), (2748, 'determined', 8), (2772, 'relief', 10), (2800, 'smile_tired', 10)]   # v205: limping to the plane
face_beats(body, FB, FEND)
# blinks: none between 2327 and 2516 except the slow fought blink at 2462 (he can't sleep)
BL = [70, 140, (236, 'slow'), 360, 520, 650, 760, 860, 1000, 1130, 1260, 1380, 1530, 1660, 1790, 1920, 2050, 2170, 2580, 2700, 2790]
blinks(body, BL)
# v202: no blink at all in the lying face shot (f2430-2516): this rig's blink shape leaves white crescents at close range
# pupils: normal -> dilated at f870-895, stay dilated
eye = bpy.data.materials['Main_Eye'].node_tree.nodes['Color Ramp'].color_ramp
for f, p1, p2 in ((1, 0.19, 0.23), (868, 0.19, 0.23), (895, 0.42, 0.46), (FEND, 0.42, 0.46)):
    eye.elements[1].position = p1; eye.elements[2].position = p2
    bpy.data.materials['Main_Eye'].node_tree.keyframe_insert(f'nodes["Color Ramp"].color_ramp.elements[1].position', frame=f)
    bpy.data.materials['Main_Eye'].node_tree.keyframe_insert(f'nodes["Color Ramp"].color_ramp.elements[2].position', frame=f)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_world.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ending.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_camera.py')).read())

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
