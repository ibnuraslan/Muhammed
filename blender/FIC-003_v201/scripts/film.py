"""FIC-003 v201 stage 2: the film.  blender -b set.blend --python film.py -- ASSETS OUT.blend
MAIN (EVA suit) performance, the mother (WOMAN), prop events, outline highlights, the one camera (baked per frame),
render settings. Beat frames from blender/director/plans/AstronautSuburb_PLAN.md (script timing; retime when the VO lands)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *
import char as CH, suit
A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]); TEX = os.path.join(AS, 'tex'); PH = os.path.join(AS, 'ph')
sc = bpy.context.scene; V = Vector; OB = bpy.data.objects; P = 'mixamorig:'
FEND = 3331; sc.frame_end = FEND
rnd = random.Random(7)
def M4(key): l = sc[key]; return Matrix([l[i * 4:i * 4 + 4] for i in range(4)])
HL = M4('MINT_HL'); H5 = M4('H5'); HM = V(sc['HM'])
MINT_YAW = math.atan2(HL[1][0], HL[0][0]); HOME_YAW = math.atan2(H5[1][0], H5[0][0])
C_CAST = coll('CAST'); C_FX = coll('FX')

def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# =============================================================== MAIN in the EVA suit
groot, rig, body = CH.append_grafter(f'{AS}/Main_rig.blend', C_CAST)
parts = suit.build(rig, body, OB['Main_Shirt'], OB['Main_Trousers'], OB['Main_Footwear'], C_CAST)
for n in ('Main_Shirt', 'Main_Trousers', 'Main_Footwear'): OB[n].hide_render = True; OB[n].hide_viewport = True
T = CH.add_ik(rig, C_CAST)
bpy.context.view_layer.update()
# helmet face light (LED strip inside the helmet rim) + visible LED strip
sp2 = rig.matrix_world @ rig.pose.bones[P + 'Spine2'].head
headw = rig.matrix_world @ rig.pose.bones[P + 'Head'].head
def on_bone_world(ob, bone):
    bpy.context.view_layer.update()
    pb = rig.pose.bones[P + bone]
    mwb = rig.matrix_world @ pb.matrix @ Matrix.Translation(V((0, pb.length, 0)))
    mw = ob.matrix_world.copy(); ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = P + bone
    ob.matrix_parent_inverse = mwb.inverted(); ob.matrix_world = mw
ld = bpy.data.lights.new('FaceLED', 'AREA'); ld.energy = 3.2; ld.size = 0.10; ld.color = (1.0, 0.86, 0.70)
fled = OB.new('FaceLED', ld); C_CAST.objects.link(fled); fled.location = headw + V((0.24, 0.0, 0.16))
fled.rotation_euler = (headw + V((0.0, 0.0, 0.06)) - fled.location).to_track_quat('-Z', 'Y').to_euler(); on_bone_world(fled, 'Spine2')
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.006, major_segments=64, minor_segments=6, location=headw + V((0.012, 0, 0.0)))
led = bpy.context.active_object; led.name = 'Suit_LEDRing'; link_to(led, C_CAST); led.data.materials.append(emit_mat('LEDStrip', '#FFE2B8', 3.0))
bm = bmesh.new(); bm.from_mesh(led.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < 0.06], context='VERTS'); bm.to_mesh(led.data); bm.free()
led.location = headw + V((0.012, 0, 0.075)); on_bone_world(led, 'Spine2')
led.visible_shadow = False
bpy.data.objects.remove(led)
fled.visible_glossy = False
# cuff display on the left forearm (placed at the cuff-read pose below)
bpy.ops.mesh.primitive_plane_add(size=1); cuff = bpy.context.active_object; cuff.name = 'CuffDisplay'; link_to(cuff, C_CAST)
cuff.scale = (0.075, 0.0375, 1); bpy.ops.object.transform_apply(scale=True)
m = bpy.data.materials.new('CuffScreen'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{TEX}/cuff_jul14.png'); em = N.new('ShaderNodeEmission'); em.name = 'E'
L.new(ti.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 2.2; L.new(em.outputs[0], N['Material Output'].inputs[0])
cuff.data.materials.append(m); CUFF_E = em
bpy.ops.mesh.primitive_cube_add(size=1); cb = bpy.context.active_object; cb.name = 'CuffBox'; link_to(cb, C_CAST)
cb.scale = (0.088, 0.05, 0.018); bpy.ops.object.transform_apply(scale=True); cb.data.materials.append(OB['Suit_Chest'].data.materials[0])
bvm = cb.modifiers.new('B', 'BEVEL'); bvm.width = 0.006; bvm.segments = 2

# ---------------------------------------------------------------- MAIN keys
ROOTK = []      # (frame, loc Vector (hips world), yaw deg, pitch deg, roll deg, 'C' const-jump or 'S' smooth)
def rk(f, loc, yaw, pitch=0.0, roll=0.0, mode='S'): ROOTK.append((f, V(loc), yaw, pitch, roll, mode))
POSE = {}       # frame -> {bone: (x,y,z) deg}
def pk(f, **bones):
    d = POSE.setdefault(f, {})
    for k, v in bones.items(): d[k] = v
FACEB = []; BLINKS = []
IKK = []        # (frame, side, loc_world, pole_world, infl)
def ik(f, side, loc, pole, infl=1.0): IKK.append((f, side, V(loc), V(pole), infl))
GRIPS = []
def gp(f, side, preset): GRIPS.append((f, side, preset))

HIP_H = 0.92                                     # hips height above the rig root
def W(f_frame_loc, yaw, local):
    """rig-local (x fwd, y left, z up from the hips) -> world, for a root at loc/yaw."""
    return f_frame_loc + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V(local)

# float base pose (zero-g neutral body posture): knees bent, slight hip flex, arms relaxed forward (IK)
FLOAT = dict(LeftUpLeg=(22, 0, -4), RightUpLeg=(14, 0, 4), LeftLeg=(-38, 0, 0), RightLeg=(-28, 0, 0),
             Spine=(6, 0, 0), Spine1=(4, 0, 0), Spine2=(2, 0, 0), Neck=(0, 0, 0), Head=(0, 0, 0),
             LeftFoot=(18, 0, 0), RightFoot=(14, 0, 0))
def fpose(f, **over):
    d = dict(FLOAT); d.update(over); pk(f, **d)
def arms_relax(f, loc, yaw, lz=-0.05, spread=0.0):
    ik(f, 'L', W(loc, yaw, (0.22, 0.26 + spread, lz)), W(loc, yaw, (-0.35, 0.55, 0.25)))
    ik(f, 'R', W(loc, yaw, (0.24, -0.26 - spread, lz - 0.02)), W(loc, yaw, (-0.35, -0.55, 0.25)))

# ---- Sh1–Sh4 EVA (f1–600): beside the hero module, facing -Y (sunlit), houses to his right (+X)
M0 = HM + V((3.4, -1.6, 0.35)); Y0 = -90.0
LOTA = OB['LotA'].location.copy()
yaw_h = math.degrees(math.atan2((LOTA - M0).y, (LOTA - M0).x))
rk(1, M0, Y0); rk(120, M0 + V((0.03, 0.0, 0.02)), Y0 + 1.5); rk(240, M0 + V((0.0, 0.02, -0.01)), Y0 + 3)
rk(300, M0 + V((0.02, 0.03, 0.0)), Y0 + 4); rk(354, M0 + V((0.05, 0.06, 0.02)), Y0 + 18)       # SAFER puffs yaw him right
rk(444, M0 + V((0.10, 0.12, 0.02)), Y0 + 30); rk(513, M0 + V((0.14, 0.16, 0.0)), Y0 + 36); rk(600, M0 + V((0.18, 0.2, 0.0)), Y0 + 38)
fpose(1); fpose(600)
# cuff read: left forearm raised in front of the chest, wrist toward his face; head pitched down
def cuff_pose(f, up=0.0):
    loc = M0; yw = Y0
    ik(f, 'L', W(loc, yw, (0.34, 0.20, 0.40 + up)), W(loc, yw, (0.02, 0.72, -0.20)))
for f in (1, 60, 110, 150, 200):
    cuff_pose(f, 0.0 if f < 150 else 0.02)
ik(1, 'R', W(M0, Y0, (0.24, -0.26, -0.07)), W(M0, Y0, (-0.35, -0.55, 0.25))); ik(200, 'R', W(M0, Y0, (0.26, -0.27, -0.05)), W(M0, Y0, (-0.35, -0.55, 0.25)))
pk(1, Neck=(3, 0, 0), Head=(4, -6, 0)); pk(110, Neck=(4, 0, 0), Head=(5, -6, 0)); pk(150, Neck=(3, 0, 0), Head=(3, -4, 0))
pk(205, Neck=(4, 6, 0), Head=(2, 10, 0))               # lifts his head, eyes right
pk(240, Neck=(-2, 14, 0), Head=(-4, 24, 0))            # "impossible": turns right toward the house
pk(262, Neck=(-3, 22, 0), Head=(-5, 32, 0)); pk(354, Neck=(-3, 24, 0), Head=(-5, 34, 0))
pk(230, Spine1=(4, 8, 0), Spine2=(2, 8, 0)); pk(354, Spine1=(4, 12, 0), Spine2=(2, 12, 0))
# arm lowers after the read (f210-250), both relaxed
for f, side, lz in ((215, 'L', 0.28), (250, 'L', -0.04)):
    ik(f, side, W(M0, Y0 + 3, (0.24, 0.27, lz)), W(M0, Y0, (-0.35, 0.55, 0.25)))
arms_relax(354, M0 + V((0.05, 0.06, 0.02)), Y0 + 18); arms_relax(513, M0 + V((0.14, 0.16, 0.0)), Y0 + 36, spread=0.03)
pk(444, Neck=(-2, 18, 0), Head=(-3, 22, 0)); pk(470, Neck=(-2, 26, 0), Head=(-3, 34, 0)); pk(513, Neck=(-1, 26, 0), Head=(-2, 32, 0))
gp(1, 'L', 'flat'); gp(200, 'L', 'flat'); gp(240, 'L', 'relaxed'); gp(1, 'R', 'relaxed')
FACEB += [(1, 'neutral', 6), (40, 'halfsmile', 16), (120, 'concentrate', 12), (170, 'neutral', 10), (200, 'focus', 10), (232, 'awe', 10), (300, 'awe_smile', 18),
          (360, 'awe', 12), (460, 'awe', 8), (520, 'awe_smile', 16)]
BLINKS += [40, 130, 186, 330, 410, 490]

# ---- Sh4 tail / Sh5: arrives at the mint porch (f700-960). MAIN-yaw facing the door (house -X)
MY = math.degrees(MINT_YAW) + 180.0
def HW(x, y, z): return HL @ V((x, y, z))
D0 = HW(3.30, 2.18, 0.45 + HIP_H + 0.16)                  # floating just off the porch, facing the door
rk(601, HW(7.8, 2.2, 2.2), MY, mode='C')
rk(800, HW(5.4, 2.2, 1.95), MY); rk(846, HW(3.65, 2.2, 0.45 + HIP_H + 0.22), MY)
rk(880, D0, MY); rk(925, HW(2.95, 2.175, 0.45 + HIP_H + 0.16), MY); rk(960, HW(2.30, 2.175, 0.45 + HIP_H + 0.14), MY)
fpose(601); fpose(960, LeftUpLeg=(18, 0, -4), RightUpLeg=(10, 0, 4))
arms_relax(601, HW(7.8, 2.2, 2.2), MY); arms_relax(846, HW(3.65, 2.2, 0.45 + HIP_H + 0.22), MY)
# right palm flat on the door (outer face x = 2.4625 + 0.012), pushes it open as the door swings (hinge y=1.70, +Z = inward)
DOOR = OB[sc['MINT_DOOR']]
def door_pt(f, ang_deg, y, z):
    """point on the door's outer face at house (y, z) when the door is open ang_deg."""
    a = math.radians(ang_deg); r = y - 1.70
    p = V((2.44 + 0.0345 * math.cos(a) - r * math.sin(a), 1.70 + r * math.cos(a) + 0.0345 * math.sin(a), z))
    return HL @ p
DOOR_K = [(847, 0.0), (880, 0.0), (900, 22.0), (925, 64.0), (948, 95.0), (3331, 95.0)]
for f, side_ in ((862, None),):
    pass
ik(850, 'R', W(D0, MY, (0.22, -0.26, -0.05)), W(D0, MY, (-0.35, -0.6, 0.2)))
ik(868, 'R', door_pt(868, 0, 2.30, 1.55), W(D0, MY, (-0.2, -0.7, 0.0)))
ik(880, 'R', door_pt(880, 0, 2.30, 1.55), W(D0, MY, (-0.2, -0.7, 0.0)))
ik(900, 'R', door_pt(900, 22, 2.30, 1.55), W(D0, MY, (-0.2, -0.7, 0.0)))
ik(915, 'R', W(HW(2.95, 2.18, 0.45 + HIP_H + 0.16), MY, (0.32, -0.24, 0.10)), W(D0, MY, (-0.3, -0.7, 0.1)))
arms_relax(945, HW(2.6, 2.175, 0.45 + HIP_H + 0.15), MY, spread=-0.04); arms_relax(960, HW(2.30, 2.175, 0.45 + HIP_H + 0.14), MY, spread=-0.04)
ik(850, 'L', W(D0, MY, (0.20, 0.27, -0.06)), W(D0, MY, (-0.35, 0.55, 0.25)))
gp(850, 'R', 'relaxed'); gp(866, 'R', 'flat'); gp(912, 'R', 'flat'); gp(930, 'R', 'relaxed')
pk(847, Neck=(2, 0, 0), Head=(4, 0, 0)); pk(872, Neck=(6, 0, 0), Head=(6, 0, 0)); pk(905, Neck=(-2, 0, 0), Head=(-4, 4, 0))
FACEB += [(847, 'focus', 10), (874, 'neutral', 6), (880, 'determined', 10), (930, 'focus', 14)]
BLINKS += [862, 940]

# ---- Sh6–Sh11 interior (f961–1974). Floor 0.45 ; hips float at 0.45 + HIP_H + 0.15
HZ = 0.45 + HIP_H + 0.15
HZB = 1.70
TBL = V(sc['TABLE']); POT = V(sc['POT'])
# Sh6 dinner: he floats at the table end, leaning in over the pot (table long axis along house X? leaning from +X side)
I6 = HW(-1.45, 1.35, HZ); Y6 = math.degrees(MINT_YAW) + 180.0
rk(961, HW(-1.10, 1.30, HZ + 0.05), Y6, 4, mode='C'); rk(1030, HW(-1.27, 1.35, HZ), Y6, 12); rk(1074, HW(-1.30, 1.30, HZ), Y6 + 8, 12)
fpose(961, LeftUpLeg=(10, 0, -4), RightUpLeg=(6, 0, 4)); fpose(1074, LeftUpLeg=(10, 0, -4), RightUpLeg=(6, 0, 4))
arms_relax(961, HW(-1.10, 1.30, HZ + 0.05), Y6, lz=-0.02); arms_relax(1074, HW(-1.30, 1.30, HZ), Y6 + 8, lz=0.0)
pk(961, Neck=(5, 0, 0), Head=(5, 0, 0)); pk(1010, Neck=(7, 0, 0), Head=(8, 3, 0)); pk(1060, Neck=(4, 0, 0), Head=(3, -10, 0))
FACEB += [(961, 'focus', 8), (990, 'disbelief', 12), (1040, 'dread', 14)]
BLINKS += [1000, 1050]
# Sh7 TV: he drifts toward the living room (TV on the cabinet at house (0.9, -2.45)), face lit by the TV
I7a = HW(-1.2, 0.2, HZ); I7b = HW(-0.4, -0.95, HZ)
YTV = math.degrees(MINT_YAW) - 90.0 + 15                  # facing house -Y (toward the TV), a bit turned
rk(1075, HW(-1.35, 0.9, HZ), Y6 - 40, 6); rk(1180, HW(-0.9, -0.4, HZ + 0.02), YTV + 10, 4); rk(1296, I7b, YTV, 2)
fpose(1075); fpose(1296)
arms_relax(1075, HW(-1.35, 0.9, HZ), Y6 - 40); arms_relax(1296, I7b, YTV)
pk(1100, Neck=(2, 8, 0), Head=(0, 10, 0)); pk(1190, Neck=(0, 0, 0), Head=(-2, 0, 0)); pk(1260, Neck=(-6, 0, 0), Head=(-8, 0, 0))
FACEB += [(1080, 'focus', 10), (1150, 'squint', 12), (1250, 'disbelief', 10)]
BLINKS += [1120, 1210, 1280]
# Sh8 sideboard photos (+Y wall, sideboard at house (-1.0, 2.45) facing -Y): he drifts along it, eyes frame to frame
YSB = math.degrees(MINT_YAW) + 90.0                       # facing house +Y
rk(1297, HW(0.05, 1.15, HZ), YSB - 10, 4, mode='C'); rk(1400, HW(-0.7, 1.25, HZ), YSB, 6); rk(1500, HW(-1.2, 1.2, HZ), YSB + 8, 6)
fpose(1297); fpose(1500)
arms_relax(1297, HW(0.05, 1.15, HZ), YSB - 10); arms_relax(1500, HW(-1.2, 1.2, HZ), YSB + 8)
pk(1297, Neck=(4, 10, 0), Head=(3, 14, 0)); pk(1345, Neck=(4, 2, 0), Head=(3, 2, 0)); pk(1395, Neck=(4, -6, 0), Head=(3, -10, 0))
pk(1445, Neck=(4, -14, 0), Head=(3, -18, 0)); pk(1500, Neck=(3, -12, 0), Head=(2, -14, 0))
FACEB += [(1300, 'focus', 10), (1340, 'disbelief', 8), (1390, 'dread', 8), (1440, 'disbelief', 8)]
BLINKS += [1320, 1420, 1490]
# Sh9 something worse: freezes, eyes slide left, head turns toward the back wall (house -X)
YBK = math.degrees(MINT_YAW) + 180.0
rk(1501, HW(-1.35, -0.15, HZB), YSB + 20, 4, mode='C'); rk(1635, HW(-1.45, -0.18, HZB), YSB + 40, 3)
fpose(1501); fpose(1635)
arms_relax(1501, HW(-1.35, -0.15, HZB), YSB + 20); arms_relax(1635, HW(-1.45, -0.18, HZB), YSB + 40)
pk(1501, Neck=(2, 0, 0), Head=(0, 0, 0)); pk(1540, Neck=(2, 4, 0), Head=(0, 6, 0)); pk(1600, Neck=(0, 22, 0), Head=(-2, 30, 0)); pk(1635, Neck=(0, 26, 0), Head=(-2, 34, 0))
FACEB += [(1501, 'dread', 6), (1530, 'neutral', 8), (1560, 'dread', 10), (1600, 'fear', 14)]
BLINKS += [1545]
# Sh10 the family photo on the back wall (house x=-4.95, centre y=0.0, z=1.85): he drifts closer
rk(1636, HW(-2.7, -0.2, HZB), YBK + 12, 2, mode='C'); rk(1740, HW(-3.45, -0.05, HZB), YBK + 8, 4); rk(1840, HW(-3.80, 0.40, HZB), YBK + 4, 4); rk(1905, HW(-3.85, 0.62, HZB), YBK + 2, 4)
fpose(1636); fpose(1905)
arms_relax(1636, HW(-2.7, -0.2, HZB), YBK + 12); arms_relax(1880, HW(-3.85, 0.62, HZB), YBK + 2)
pk(1636, Neck=(-4, 0, 0), Head=(-6, 0, 0)); pk(1760, Neck=(-6, 0, 0), Head=(-8, 0, 2)); pk(1830, Neck=(-6, 6, 0), Head=(-8, 8, 0))
pk(1850, Neck=(-6, -6, 0), Head=(-8, -8, 0)); pk(1870, Neck=(-6, 5, 0), Head=(-8, 6, 0)); pk(1905, Neck=(-6, 0, 0), Head=(-8, 0, 0))
FACEB += [(1640, 'fear', 10), (1700, 'disbelief', 14), (1790, 'grief', 16), (1860, 'disbelief', 10)]
BLINKS += [1720, 1810, 1890]
# Sh11 macro: the photo's stamp JUL 15 with his raised left cuff (JUL 14) beside it, not touching
I11 = HW(-4.05, 0.62, HZB)
rk(1906, I11, YBK + 4, 3, mode='C'); rk(1974, I11 + V((0, 0, 0.0)), YBK + 4, 3)
fpose(1906); fpose(1974)
STAMP = HW(-4.88, 0.36, 1.86)                             # bottom-right corner of the family photo (set below)
ik(1906, 'L', HW(-4.68, 0.30, 1.72), HW(-4.0, 0.0, 1.3)); ik(1974, 'L', HW(-4.69, 0.30, 1.73), HW(-4.0, 0.0, 1.3))
ik(1906, 'R', W(I11, YBK + 4, (0.22, -0.27, -0.05)), W(I11, YBK + 4, (-0.35, -0.55, 0.25)))
FACEB += [(1906, 'fear', 6)]
# Sh12 rushes to the front window: spins on puffs, jets across the room (path avoids table/chairs/coffee table)
YW = math.degrees(MINT_YAW)                                 # facing house +X (the window)
rk(1975, HW(-4.05, 0.62, HZB), YBK + 2, 3, mode='C'); rk(1995, HW(-3.75, 0.20, HZB), YBK + 90, 6); rk(2012, HW(-3.55, -0.2, HZB), YW + 10, 22)
rk(2060, HW(-1.0, -0.22, HZB - 0.05), YW + 4, 30); rk(2100, HW(1.4, -0.55, HZ + 0.06), YW, 24); rk(2130, HW(2.55, -0.70, HZ + 0.02), YW, 8)
fpose(1975); pk(2012, LeftUpLeg=(4, 0, -4), RightUpLeg=(0, 0, 4), LeftLeg=(-18, 0, 0), RightLeg=(-12, 0, 0)); pk(2100, LeftUpLeg=(6, 0, -4), RightUpLeg=(2, 0, 4), LeftLeg=(-20, 0, 0), RightLeg=(-14, 0, 0)); fpose(2130)
arms_relax(1975, HW(-4.05, 0.62, HZB), YBK + 2); arms_relax(1995, HW(-3.75, 0.20, HZB), YBK + 90)
for f, loc, yw, pit in ((2012, HW(-3.55, -0.2, HZB), YW + 10, 22), (2060, HW(-1.0, -0.22, HZB - 0.05), YW + 4, 30), (2100, HW(1.4, -0.55, HZ + 0.06), YW, 24)):
    ik(f, 'L', W(loc, yw, (0.42, 0.24, 0.25)), W(loc, yw, (0.0, 0.6, -0.3))); ik(f, 'R', W(loc, yw, (0.42, -0.24, 0.25)), W(loc, yw, (0.0, -0.6, -0.3)))
pk(1975, Neck=(-6, 0, 0), Head=(-8, 0, 0)); pk(2012, Neck=(-14, 0, 0), Head=(-12, 0, 0)); pk(2100, Neck=(-12, 0, 0), Head=(-10, 0, 0))
FACEB += [(1975, 'fear', 4), (2010, 'panic', 8)]
BLINKS += [2040]
# Sh13 at the window: right palm flat on the glass (inner face house x=3.17), the station dissolves outside
WIN = HW(2.62, -0.70, HZ)
rk(2131, WIN, YW, 4, mode='S'); rk(2352, WIN + V((0, 0, 0)), YW - 3, 2)
fpose(2131); fpose(2352)
ik(2131, 'R', W(WIN, YW, (0.38, -0.22, 0.25)), W(WIN, YW, (0.0, -0.7, -0.2))); ik(2148, 'R', HW(3.15, -0.92, 1.85), W(WIN, YW, (0.0, -0.7, -0.2)))
ik(2352, 'R', HW(3.15, -0.92, 1.85), W(WIN, YW, (0.0, -0.7, -0.2)))
ik(2131, 'L', W(WIN, YW, (0.36, 0.24, 0.22)), W(WIN, YW, (0.0, 0.6, -0.3))); ik(2170, 'L', W(WIN, YW, (0.22, 0.27, -0.04)), W(WIN, YW, (-0.35, 0.55, 0.25)))
gp(2131, 'R', 'flat'); gp(2131, 'L', 'relaxed')
pk(2131, Neck=(-4, 0, 0), Head=(-6, 0, 0)); pk(2260, Neck=(-8, 4, 0), Head=(-10, 4, 0)); pk(2300, Neck=(-8, -4, 0), Head=(-10, -6, 0)); pk(2330, Neck=(-8, 3, 0), Head=(-10, 4, 0))
FACEB += [(2140, 'fear', 6), (2240, 'disbelief', 10), (2300, 'no', 6), (2330, 'grief', 12)]
BLINKS += [2200, 2280]
# Sh14–Sh19: stays at the window (palm on the glass), eyes up at the materialising house; MCU insert at f2840–2900
rk(2532, WIN, YW - 4, 1); rk(3331, WIN + V((0, 0, 0.01)), YW - 4, 1)
fpose(2532); fpose(3331)
ik(2532, 'R', HW(3.15, -0.92, 1.85), W(WIN, YW, (0.0, -0.7, -0.2))); ik(3331, 'R', HW(3.15, -0.92, 1.85), W(WIN, YW, (0.0, -0.7, -0.2)))
ik(2532, 'L', W(WIN, YW, (0.22, 0.27, -0.04)), W(WIN, YW, (-0.35, 0.55, 0.25))); ik(3331, 'L', W(WIN, YW, (0.22, 0.27, -0.04)), W(WIN, YW, (-0.35, 0.55, 0.25)))
pk(2360, Neck=(-10, 0, 0), Head=(-14, 0, 0)); pk(2500, Neck=(-8, 0, 0), Head=(-10, 0, 0)); pk(2850, Neck=(-6, 0, 0), Head=(-6, 0, 2))
FACEB += [(2365, 'awe', 12), (2480, 'disbelief', 14), (2545, 'grief', 18), (2840, 'grief', 6), (2862, 'mom', 6), (2885, 'grief', 10)]
BLINKS += [2420, 2600, 2870, 3000, 3200]

def _fill_teleports():
    ks = sorted(ROOTK, key=lambda k: k[0]); have = {(k[0], k[1]) for k in IKK}
    for i, k in enumerate(ks):
        if k[5] != 'C' or i == 0: continue
        fc = k[0]; prev = ks[i - 1]
        if (fc - 1, 'L') not in have: arms_relax(fc - 1, prev[1], prev[2])
        if (fc, 'L') not in have: arms_relax(fc, k[1], k[2])
        for s_ in ('L', 'R'):
            have.add((fc - 1, s_)); have.add((fc, s_))
_fill_teleports()
# ---------------------------------------------------------------- bake MAIN root (per frame, PCHIP within S runs)
EXTRA = {'disbelief': {'surprised': 0.3, 'brows_up': 0.6, 'eyes_wide': 0.4},
         'dread': {'brows_sad': 0.55, 'brows_down': 0.2, 'eyes_wide': 0.35, 'frown': 0.2},
         'fear': {'eyes_wide': 0.75, 'brows_sad': 0.55, 'surprised': 0.22},
         'panic': {'eyes_wide': 0.8, 'brows_angry': 0.25, 'brows_up': 0.3, 'vis_E': 0.3},
         'grief': {'sad': 0.65, 'brows_sad': 0.75, 'frown': 0.25},
         'no': {'vis_O': 0.4, 'brows_sad': 0.6, 'eyes_wide': 0.4},
         'mom': {'vis_M': 0.6, 'brows_sad': 0.7, 'sad': 0.4},
         'speak_A': {'vis_A': 0.55}, 'speak_O': {'vis_O': 0.6}, 'speak_E': {'vis_E': 0.5}, 'speak_M': {'vis_M': 0.5}}
CH.EXPR.update(EXTRA)
# dark mouth interior (a lit, light-grey mouth bag read as a grey lump when the jaw opens)
for _mn, _hx in (('Main_MouthBag_mat', '#1A0C0C'), ('Main_MouthDark', '#120808'), ('Main_Tongue_mat', '#5A2A2A')):
    _m = bpy.data.materials.get(_mn)
    if _m and _m.use_nodes and _m.node_tree.nodes.get('Principled BSDF'):
        _p = _m.node_tree.nodes['Principled BSDF']; _p.inputs['Base Color'].default_value = (*srgb(_hx), 1); _p.inputs['Roughness'].default_value = 0.8
        for _l in list(_p.inputs['Base Color'].links): _m.node_tree.links.remove(_l)
def bake_root(root_obj, keys, f0=1, f1=FEND, bob=0.012, bob_rate=0.045):
    ks = sorted(keys, key=lambda k: k[0])
    runs = []; cur = []
    for k in ks:
        if k[5] == 'C' and cur: runs.append(cur); cur = []
        cur.append(k)
    if cur: runs.append(cur)
    for ri, run in enumerate(runs):
        a = run[0][0]; b = runs[ri + 1][0][0] - 1 if ri + 1 < len(runs) else f1
        xs = [k[0] for k in run]
        fn = [pchip(xs, [k[1][i] for k in run]) for i in range(3)] if len(run) > 1 else None
        fy = pchip(xs, [k[2] for k in run]) if len(run) > 1 else None
        fp = pchip(xs, [k[3] for k in run]) if len(run) > 1 else None
        fr = pchip(xs, [k[4] for k in run]) if len(run) > 1 else None
        for f in range(a, b + 1):
            if fn: loc = V([fn[i](f) for i in range(3)]); yw, pt, rl = fy(f), fp(f), fr(f)
            else: loc = run[0][1]; yw, pt, rl = run[0][2], run[0][3], run[0][4]
            loc = loc + V((0, 0, bob * math.sin(f * bob_rate)))
            root_obj.location = loc - V((0, 0, HIP_H))
            root_obj.rotation_euler = Euler((math.radians(rl), math.radians(pt), math.radians(yw)), 'XYZ')
            root_obj.keyframe_insert('location', frame=f); root_obj.keyframe_insert('rotation_euler', frame=f)
    set_interp(root_obj, 'LINEAR')
bake_root(groot, ROOTK)

def root_at(f, keys):
    """sampled (hip loc, yaw) of the baked root at frame f."""
    sc.frame_set(f); return groot.location + V((0, 0, HIP_H)), math.degrees(groot.rotation_euler.z)

# FK pose keys + breathing on Spine2
for f in sorted(POSE): CH.key_pose(rig, f, POSE[f])
for f in range(1, FEND + 1, 40):
    pb = rig.pose.bones[P + 'Spine2']; q = pb.rotation_quaternion.copy() if pb.rotation_mode == 'QUATERNION' else None
for side in ('L', 'R'):
    rows = sorted([k for k in IKK if k[1] == side], key=lambda k: k[0])
    for (f, s_, loc, pole, infl) in rows:
        CH.key_ik(T, side, f, loc, (0, 0, 0), pole, infl, 0.0)
for f, side, preset in sorted(GRIPS): CH.grip(rig, f, side, preset)
CH.face_beats(body, FACEB, FEND)
CH.blinks(body, BLINKS)
# mother's line is the VO; MAIN's "Mom?" insert visemes handled by 'mom'

# cuff display: placed on the left forearm at the cuff-read pose (f100), facing his eyes
sc.frame_set(100); bpy.context.view_layer.update()
fa = rig.pose.bones[P + 'LeftForeArm']; hb = rig.pose.bones[P + 'LeftHand']
wrist = rig.matrix_world @ hb.head; elbow = rig.matrix_world @ fa.head
eye = rig.matrix_world @ (rig.pose.bones[P + 'Head'].head + V((0, 0, 0.0))) + V((0, 0, 0.08))
axis = (wrist - elbow).normalized(); cpos = wrist - axis * 0.10
to_eye = (eye - cpos); nrm = (to_eye - axis * to_eye.dot(axis)).normalized()
cpos = cpos + nrm * 0.055
rotm = Matrix((axis, nrm.cross(axis), nrm)).transposed()
for o, off in ((cuff, 0.0115), (cb, 0.0)):
    o.matrix_world = Matrix.Translation(cpos + nrm * off) @ rotm.to_4x4()
    on_bone_world(o, 'LeftForeArm')
# cuff beeps (display brightens) at f120 and f1915
for f, v in ((1, 2.2), (118, 2.2), (121, 6.0), (135, 2.4), (1913, 2.4), (1916, 6.5), (1932, 2.6)):
    CUFF_E.inputs['Strength'].default_value = v; CUFF_E.inputs['Strength'].keyframe_insert('default_value', frame=f)

# =============================================================== the MOTHER (WOMAN) at the childhood home
with bpy.data.libraries.load(f'{AS}/Woman_rig.blend', link=False) as (s_, d_): d_.collections = ['Woman']
cw = d_.collections[0]; C_CAST.children.link(cw)
wrig = OB['Woman_Rig']; wbody = OB['Woman_Body']
wroot = OB.new('Woman_ROOT', None); C_CAST.objects.link(wroot)
off = wrig.location.copy(); wrig.parent = wroot; wrig.location = off
# rose cardigan + grey-streaked hair
for mt in bpy.data.materials:
    if mt.name.startswith('Woman_Shirt'):
        for n in mt.node_tree.nodes:
            if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
                n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#C98490'), 1)
    if mt.name.startswith('Woman_Hair') and mt.use_nodes:
        N = mt.node_tree.nodes; L = mt.node_tree.links; Pb = N.get('Principled BSDF')
        if Pb and Pb.inputs['Base Color'].links:
            src = Pb.inputs['Base Color'].links[0].from_socket
            tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexWave'); nz.inputs['Scale'].default_value = 18.0; nz.inputs['Distortion'].default_value = 8
            L.new(tc.outputs['Object'], nz.inputs['Vector'])
            mr = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 0.55
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs[6])
            mx.inputs[7].default_value = (*srgb('#9E9A96'), 1); L.new(mx.outputs[2], Pb.inputs['Base Color'])
def H5W(x, y, z): return H5 @ V((x, y, z))
WY = math.degrees(HOME_YAW)
WFZ = 1.50
# hidden until the door opens; stands just inside the doorway, then one step out onto the porch (framed knees-up)
WK = [(2600, H5W(2.85, 0.75, WFZ), WY), (2745, H5W(2.85, 0.75, WFZ), WY), (2775, H5W(3.30, 0.75, WFZ + 0.015), WY), (2800, H5W(3.72, 0.76, WFZ), WY), (3331, H5W(3.74, 0.76, WFZ), WY)]
for f, loc, yw in WK:
    wroot.location = loc; wroot.rotation_euler = (0, 0, math.radians(yw))
    wroot.keyframe_insert('location', frame=f); wroot.keyframe_insert('rotation_euler', frame=f)
# arms relaxed at her sides through her own IK empties
for s_, sg in (('L', 1), ('R', -1)):
    tgt = OB['Woman_IK_' + s_]; pole = OB['Woman_Pole_' + s_]
    fa_ = wrig.pose.bones[P + ('Left' if s_ == 'L' else 'Right') + 'ForeArm']
    ikc = next(c for c in fa_.constraints if c.type == 'IK'); ikc.influence = 1.0; ikc.keyframe_insert('influence', frame=1)
    for c in wrig.pose.bones[P + ('Left' if s_ == 'L' else 'Right') + 'Hand'].constraints: c.influence = 0.0
    tgt.parent = wroot; pole.parent = wroot; tgt.matrix_parent_inverse = Matrix(); pole.matrix_parent_inverse = Matrix()
    for f, dz, dx in ((1, 0.0, 0.0), (2760, 0.0, 0.0), (2775, 0.03, 0.04), (2800, 0.0, 0.0), (3000, 0.02, 0.06), (3331, 0.02, 0.06)):
        tgt.location = (0.05 + dx, sg * 0.235, 0.80 + dz); pole.location = (-0.5, sg * 0.35, 1.15)
        tgt.keyframe_insert('location', frame=f); pole.keyframe_insert('location', frame=f)
WPOSE = {2600: dict(Spine=(0, 0, 0), Head=(0, 0, 0), Neck=(0, 0, 0)),
         2760: dict(Spine=(2, 0, 2), Head=(0, 0, 0)), 2778: dict(Spine=(3, 0, -2), Head=(2, 0, 1)), 2800: dict(Spine=(0, 0, 0), Head=(0, 0, 4)),
         2830: dict(Head=(-2, 0, 6)), 3008: dict(Head=(-3, 0, 6)), 3060: dict(Head=(-4, 4, 4)), 3110: dict(Head=(-3, -14, 2)), 3141: dict(Head=(-3, -18, 2)), 3331: dict(Head=(-2, -6, 4))}
for f, d in WPOSE.items(): CH.key_pose(wrig, f, d)
# her face: warm soft smile; lip sync for "You took longer than the others" (f3008-3141)
WF = [(2600, 'warm', 8), (2760, 'warm', 10), (2900, 'knowing', 18)]
# lip sync keyed from the client VO word times (FIC-003_VO.words.json), mapped back into plan frames (timemap)
import json as _json, timemap as _TM
_W = _json.load(open(os.path.join(AS, 'FIC-003_VO.words.json')))
_VIS = {'you': ['speak_O'], 'took': ['speak_O', 'speak_M'], 'longer': ['speak_A', 'speak_E'], 'than': ['speak_A'], 'the': ['speak_E'],
        'others.': ['speak_O', 'speak_E'], 'others': ['speak_O', 'speak_E']}
_i0 = max(i for i, w in enumerate(_W) if w[2].lower().startswith('you'))
LIPS = []
for w in _W[_i0:]:
    vs = _VIS.get(w[2].lower().strip(',.'), ['speak_A']); d = (w[1] - w[0]) / len(vs)
    for k, v in enumerate(vs): LIPS.append((round(_TM.unwarp(_TM.F(w[0] + k * d))), v))
LIPS.append((round(_TM.unwarp(_TM.F(_W[-1][1] + 0.05))), 'knowing'))
for f, nm in LIPS: WF.append((f, nm, 4))
WF.append((3150, 'knowing', 10))
CH.face_beats(wbody, WF, FEND)
CH.blinks(wbody, [2770, 2950, 3090, 3240])
show_ranges(wbody, [], FEND) if False else None
for o in cw.objects:
    if o.type == 'MESH': show_ranges(o, [(2600, FEND)])

# =============================================================== props & events
# mint door swing
for f, a in DOOR_K:
    DOOR.rotation_mode = 'XYZ'; base = DOOR.rotation_euler.copy()
mint_base = OB[sc['MINT_DOOR']].rotation_euler.z
for f, a in DOOR_K:
    DOOR.rotation_euler.z = mint_base + math.radians(a); DOOR.keyframe_insert('rotation_euler', index=2, frame=f)
# childhood door: knob turns (no hand), door swings inward f2650-2700
HD = OB[sc['HOME_DOOR']]; hbase = HD.rotation_euler.z
for f, a in ((1, 0.0), (2648, 0.0), (2668, 10.0), (2700, 72.0), (2724, 82.0)):
    HD.rotation_euler.z = hbase + math.radians(a); HD.keyframe_insert('rotation_euler', index=2, frame=f)
for o in OB:
    if o.name.startswith('HomeDoor_Knob') and o.parent == HD:
        for f, a in ((1, 0), (2634, 0), (2646, -45), (2700, -45), (2720, 0)):
            o.rotation_euler.x = math.radians(a); o.keyframe_insert('rotation_euler', index=0, frame=f)
# station dissolve (STATION_T 0 -> 1.3 over f2250-2350), home build (HOME_T 0 -> 1.3 over f2365-2500): keyed scene props
for f, v in ((1, 0.0), (2250, 0.0), (2350, 1.3), (FEND, 1.3)):
    sc['STATION_T'] = v; sc.keyframe_insert('["STATION_T"]', frame=f)
for f, v in ((1, 0.0), (2353, 0.05), (2500, 1.3), (FEND, 1.3)):
    sc['HOME_T'] = v; sc.keyframe_insert('["HOME_T"]', frame=f)
set_interp(sc, 'LINEAR')
# childhood lights off until the house is built (they would light the station earlier)
for nm, e in (('HomeHallLight', None), ('PorchLight', None), ('PorchKey', None), ('PorchFill', None)):
    lo = OB[nm]; e = lo.data.energy
    for f, v in ((1, 0.0), (2400, 0.0), (2500, e), (FEND, e)):
        lo.data.energy = v; lo.data.keyframe_insert('energy', frame=f)
# station whole collection + hero module off after the dissolve (also blocks no rays then)
for o in list(bpy.data.collections['STATION'].all_objects):
    if o.type == 'MESH': key_hide(o, 2352, True)
for o in list(bpy.data.collections['CHILDHOOD'].all_objects):
    if o.type in ('MESH', 'LIGHT'): key_hide(o, 2360, False) if False else None
for o in list(bpy.data.collections['CHILDHOOD'].all_objects):
    if o.type == 'MESH': show_ranges(o, [(2362, FEND)])
# cyan dissolve light on his face at the window (f2250-2352), gold build light (f2365-2500)
ld = bpy.data.lights.new('DissolveGlow', 'AREA'); ld.size = 1.2; ld.color = (0.4, 0.95, 1.0); dgl = OB.new('DissolveGlow', ld); C_FX.objects.link(dgl)
dgl.location = HW(4.4, -0.7, 1.9); dgl.rotation_euler = (HW(2.6, -0.7, 1.9) - dgl.location).to_track_quat('-Z', 'Y').to_euler()
for f, v, col in ((1, 0, (0.4, 0.95, 1.0)), (2245, 0, (0.4, 0.95, 1.0)), (2290, 45, (0.4, 0.95, 1.0)), (2350, 30, (0.4, 0.95, 1.0)), (2362, 0, (1.0, 0.8, 0.4)),
                  (2380, 30, (1.0, 0.8, 0.4)), (2500, 20, (1.0, 0.8, 0.4)), (2530, 0, (1.0, 0.8, 0.4))):
    ld.energy = v; ld.color = col; ld.keyframe_insert('energy', frame=f); ld.keyframe_insert('color', frame=f)

# lots drift: slow spins; LotA tumbles a little more; LotB slides out from behind LotA (f430-520)
for k, nm in enumerate(sc['LOTS'].split(',')):
    pv = OB[nm]; r0 = pv.rotation_euler.copy(); rate = 0.0 if nm in ('LotMint',) else (4.0 if nm == 'LotA' else 1.2 + 0.4 * (k % 3))
    tilt = 0.0 if nm == 'LotMint' else (2.2 if nm == 'LotA' else 0.6)
    pv.rotation_euler = r0; pv.keyframe_insert('rotation_euler', frame=1)
    pv.rotation_euler = (r0.x + math.radians(tilt * FEND / 60), r0.y + math.radians(tilt * 0.5 * FEND / 60), r0.z + math.radians(rate * FEND / 60))
    pv.keyframe_insert('rotation_euler', frame=FEND); set_interp(pv, 'LINEAR')
pvB = OB['LotB']; bend = pvB.location.copy(); bstart = LOTA + (LOTA - M0).normalized() * 30.0 + V((0, 0, -4))
for f, p in ((1, bstart), (430, bstart), (520, bend), (FEND, bend + (bend - bstart).normalized() * 6.0)):
    pvB.location = p; pvB.keyframe_insert('location', frame=f)
# a far tiny lot behind MAIN's head for the hook (out of focus, top right)
# (reuse LotI: move it far behind the station on the -Y side for f1-354, then back)
pvI = OB['LotI']; iend = pvI.location.copy()
for f, p, mode in ((1, V((-40.0, -230.0, 18.0)), 'C'), (354, V((-34.0, -226.0, 17.0)), 'C'), (355, iend, 'C')):
    pvI.location = p; pvI.keyframe_insert('location', frame=f)
for fc in iter_fcurves(pvI.animation_data.action):
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if kp.co.x < 354 else 'CONSTANT'
# interior: steam over the pot (3 noise-alpha cards), TV screen + ticker, photo frames, family photo, tags
INTR = OB['InteriorRoot']
def iobj(o, loc, rot=(0, 0, 0)):
    o.parent = INTR; o.location = loc; o.rotation_euler = rot; return o
steam_m = bpy.data.materials.new('Steam'); steam_m.use_nodes = True; N = steam_m.node_tree.nodes; L = steam_m.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], nz.inputs['Vector'])
gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'QUADRATIC_SPHERE'; mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Location'].default_value = (-0.5, -0.5, 0)
mp2.inputs['Scale'].default_value = (1.6, 1.0, 1.0); L.new(tc.outputs['Generated'], mp2.inputs['Vector']); L.new(mp2.outputs[0], gr.inputs['Vector'])
ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], ml.inputs[0]); L.new(gr.outputs['Fac'], ml.inputs[1])
mr = N.new('ShaderNodeMapRange'); L.new(ml.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.08; mr.inputs['From Max'].default_value = 0.38
mr.inputs['To Max'].default_value = 0.8
em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 0.97, 0.93, 1); em.inputs['Strength'].default_value = 1.3
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(mr.outputs['Result'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N['Material Output'].inputs[0])
mp.inputs['Location'].keyframe_insert('default_value', frame=1)
mp.inputs['Location'].default_value = (0.0, 0.0, -9.0); mp.inputs['Location'].keyframe_insert('default_value', frame=FEND)
for fc in steam_m.node_tree.animation_data.action.fcurves if hasattr(steam_m.node_tree.animation_data.action, 'fcurves') else iter_fcurves(steam_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for k in range(3):
    bpy.ops.mesh.primitive_plane_add(size=1); s_ = bpy.context.active_object; s_.name = 'Steam%d' % k; link_to(s_, C_FX)
    s_.scale = (0.32, 0.5, 1); bpy.ops.object.transform_apply(scale=True); s_.data.materials.append(steam_m)
    iobj(s_, V((POT.x + (k - 1) * 0.04, POT.y, POT.z + 0.30)), (math.radians(90), 0, math.radians(k * 60)))
    s_.visible_shadow = False
# CRT TV on the cabinet (house (0.9,-2.45)), facing +Y (into the room)
cab = OB['TVCabinet']; bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()
_hit, _loc, _n, _i, _ob, _m = sc.ray_cast(_dg, HL @ V((0.9, -2.45, 2.6)), V((0, 0, -1)))
cab_top = _loc.z if (_hit and (HL.inverted() @ _loc).z < 2.0) else (HL @ V((0, 0, 1.2))).z
print('CAB TOP', _ob.name if _hit else None, round((HL.inverted() @ V((0, 0, cab_top))).z, 3))
tvr, tvm = import_glb(f'{AS}/glb/crt2.glb', C_INT_TV := coll('TV'), 'CRT', 0.62)
for o in tvm: pass
tvr.parent = INTR; tvr.matrix_parent_inverse = Matrix()
tvr.location = V((0.9, -2.42, 0.0)); bpy.context.view_layer.update()
cab_top_local = (HL.inverted() @ V((0, 0, cab_top))).z if False else cab_top - HL.translation.z
tvr.location = V((0.9, -2.40, cab_top_local)); tvr.rotation_euler = (0, 0, math.radians(180))
bpy.context.view_layer.update()
# screen plane slightly in front of the CRT's glass (computed from its bbox)
pts = [o.matrix_world @ V(c) for o in tvm for c in o.bound_box]
hinv = HL.inverted(); lp = [hinv @ p for p in pts]
ymax = max(p.y for p in lp); cx = (min(p.x for p in lp) + max(p.x for p in lp)) / 2; cz = (min(p.z for p in lp) + max(p.z for p in lp)) / 2
bpy.ops.mesh.primitive_plane_add(size=1); scr = bpy.context.active_object; scr.name = 'TVScreen'; link_to(scr, C_FX)
scr.scale = (0.40, 0.30, 1); bpy.ops.object.transform_apply(scale=True)
m = bpy.data.materials.new('TVScreenM'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{TEX}/tv_news.png')
tc = N.new('ShaderNodeTexCoord'); sxyz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sxyz.inputs[0])
wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 120
L.new(tc.outputs['UV'], wv.inputs['Vector'])
scan = N.new('ShaderNodeMapRange'); L.new(wv.outputs['Fac'], scan.inputs['Value']); scan.inputs['To Min'].default_value = 0.82; scan.inputs['To Max'].default_value = 1.0
roll = N.new('ShaderNodeMath'); roll.operation = 'MULTIPLY'; L.new(sxyz.outputs['Y'], roll.inputs[0]); roll.inputs[1].default_value = 1.0
mxc = N.new('ShaderNodeMix'); mxc.data_type = 'RGBA'; mxc.blend_type = 'MULTIPLY'; mxc.inputs['Factor'].default_value = 1.0
L.new(ti.outputs['Color'], mxc.inputs[6]); L.new(scan.outputs['Result'], mxc.inputs[7])
em = N.new('ShaderNodeEmission'); em.name = 'E'; L.new(mxc.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 2.4
L.new(em.outputs[0], N['Material Output'].inputs[0]); scr.data.materials.append(m); TVE = em
wv.inputs['Phase Offset'].keyframe_insert('default_value', frame=1); wv.inputs['Phase Offset'].default_value = 300.0; wv.inputs['Phase Offset'].keyframe_insert('default_value', frame=FEND)
set_interp(m.node_tree, 'LINEAR')
iobj(scr, V((cx, ymax + 0.004, cz + 0.02)), (math.radians(90), 0, math.radians(180)))
scr['tvscreen'] = 1
# "1997" pulse (f1262-1290)
for f, v in ((1, 2.4), (1262, 2.4), (1270, 5.0), (1282, 2.6)):
    TVE.inputs['Strength'].default_value = v; TVE.inputs['Strength'].keyframe_insert('default_value', frame=f)
ld = bpy.data.lights.new('TVGlow', 'AREA'); ld.size = 0.5; ld.energy = 25; ld.color = (0.55, 0.7, 1.0)
tvg = OB.new('TVGlow', ld); C_FX.objects.link(tvg); iobj(tvg, V((cx, ymax + 0.25, cz)), (math.radians(-90), 0, 0))
# photo frames on the sideboard (missing people): standing frames with the vintage prints, tags pop beside each
sb = OB['Sideboard']; bpy.context.view_layer.update()
sb_top = max((o.matrix_world @ V(c)).z for o in sb.children_recursive if o.type == 'MESH' for c in o.bound_box) - HL.translation.z
def photo_plane(name, img, w, h, loc, rot, parent=INTR, strength=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name; link_to(o, C_FX)
    o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name + 'M'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(img, check_existing=True); L.new(ti.outputs['Color'], Pb.inputs['Base Color'])
    Pb.inputs['Roughness'].default_value = 0.35
    if ti.image.channels == 4 or img.endswith('.png'): L.new(ti.outputs['Alpha'], Pb.inputs['Alpha'])
    if strength:
        L.new(ti.outputs['Color'], Pb.inputs['Emission Color']); Pb.inputs['Emission Strength'].default_value = strength
    o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
frame_mat = smat_ = mat_basic('FrameWood', '#5A3A22', 0.45)
gilt = mat_basic('Gilt', '#C8A04A', 0.3, metal=1.0)
def frame_box(name, w, h, d, loc, rot, mat, parent=INTR, border=0.035):
    objs = []
    for (dx, dz, sx, sz) in ((0, h / 2, w + border * 2, border), (0, -h / 2, w + border * 2, border), (w / 2, 0, border, h), (-w / 2, 0, border, h)):
        bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.active_object; b.name = name; link_to(b, C_FX)
        b.scale = (sx, d, sz); bpy.ops.object.transform_apply(scale=True); b.location = (dx, 0, dz); b.data.materials.append(mat)
        bv = b.modifiers.new('B', 'BEVEL'); bv.width = border * 0.3; bv.segments = 2; objs.append(b)
    root = OB.new(name + '_root', None); C_FX.objects.link(root)
    for b in objs: b.parent = root
    bpy.ops.mesh.primitive_cube_add(size=1); bk = bpy.context.active_object; bk.name = name + '_back'; link_to(bk, C_FX)
    bk.scale = (w + border, d * 0.5, h + border); bpy.ops.object.transform_apply(scale=True); bk.location = (0, d * 0.4, 0); bk.parent = root; bk.data.materials.append(mat)
    root.parent = parent; root.location = loc; root.rotation_euler = rot
    return root, objs + [bk]
PHOTOS = []
for k, (img, yr) in enumerate((('photo_missing_1.jpg', '1979'), ('photo_missing_2.jpg', '1986'), ('photo_missing_3.jpg', '1992'))):
    x = -0.45 - k * 0.42; z = sb_top + 0.17
    fr, fobjs = frame_box('MissFrame%d' % k, 0.22, 0.28, 0.025, V((x, 2.42, z)), (math.radians(-8), 0, 0), frame_mat)
    ph = photo_plane('MissPhoto%d' % k, f'{TEX}/{img}', 0.22, 0.28, V((0, -0.014, 0)), (math.radians(90), 0, 0), parent=fr)
    tag = photo_plane('Tag%s' % yr, f'{TEX}/tag_{yr}.png', 0.19, 0.07, V((0.0, -0.03, 0.215)), (math.radians(90), 0, 0), parent=fr, strength=0.6)
    PHOTOS.append((fr, fobjs + [ph], tag))
    f0 = 1330 + 50 * k
    for f, s in ((1, 0.0), (f0 - 1, 0.0), (f0 + 6, 1.18), (f0 + 11, 1.0), (FEND, 1.0)):
        tag.scale = (s, s, s); tag.keyframe_insert('scale', frame=f)
    show_ranges(tag, [(f0, 1500)])
# the family photo (big gilded frame) on the back wall (house x = -4.95), centre y 0, z 1.85
FP_W, FP_H = 0.96, 0.74
ffr, fobjs = frame_box('FamilyFrame', FP_W, FP_H, 0.04, V((-4.92, 0.0, 2.15)), (0, 0, math.radians(90)), gilt, border=0.07)
fph = photo_plane('FamilyPhoto', f'{TEX}/family_photo_stamped.jpg', FP_W, FP_H, V((0, -0.022, 0)), (math.radians(90), 0, 0), parent=ffr)
# small extra frames on the walls so the room reads lived-in
for k, (loc, rot, w, h) in enumerate(((V((-4.92, 1.5, 2.05)), (0, 0, math.radians(90)), 0.36, 0.46), (V((-4.92, -1.5, 2.05)), (0, 0, math.radians(90)), 0.36, 0.46))):
    r_, ob_ = frame_box('WallFrame%d' % k, w, h, 0.03, loc, rot, frame_mat)
    photo_plane('WallArt%d' % k, f'{TEX}/photo_missing_%d.jpg' % (2 if k else 1), w, h, V((0, -0.016, 0)), (math.radians(90), 0, 0), parent=r_)
# family photo stamp pulse: emissive overlay plane on "JUL 15" (f1934-1960)
bpy.context.view_layer.update()
stamp_ol = None and photo_plane('StampGlow', f'{TEX}/family_photo_stamped.jpg', FP_W, FP_H, V((0, -0.024, 0)), (math.radians(90), 0, 0), parent=ffr, strength=0.0)


OUTLINES = False
# =============================================================== outline devices (inverted hull, neon, 12 f in/out)
def outline(name, objs, thick, hexc, f_on, f_off, strength=10.0):
    if not OUTLINES: return []      # director rule (Dec 24): no glowing outlines on people or objects
    m = bpy.data.materials.new('OL_' + name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    gm = N.new('ShaderNodeNewGeometry'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(hexc), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(gm.outputs['Backfacing'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0])
    for f, v in ((1, 0.0), (f_on, 0.0), (f_on + 12, strength), (f_off - 12, strength), (f_off, 0.0)):
        em.inputs['Strength'].default_value = v; em.inputs['Strength'].keyframe_insert('default_value', frame=f)
    out = []
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        dims = o.dimensions
        if max(dims) < 0.03 or len(o.data.polygons) < 8: continue
        c = o.copy(); c.name = 'OL_' + name + '_' + o.name; C_FX.objects.link(c)      # mesh data SHARED (size), materials per object
        c.parent = o.parent; c.parent_type = o.parent_type; c.parent_bone = o.parent_bone
        c.matrix_parent_inverse = o.matrix_parent_inverse.copy(); c.matrix_world = o.matrix_world.copy()
        if len(c.material_slots) == 0: continue
        for sl in c.material_slots: sl.link = 'OBJECT'; sl.material = m
        for md in list(c.modifiers):
            if md.type in ('BOOLEAN', 'PARTICLE_SYSTEM'): c.modifiers.remove(md)
        sm = c.modifiers.new('OL', 'DISPLACE'); sm.direction = 'NORMAL'; sm.strength = thick; sm.mid_level = 0.0
        c.visible_shadow = False; c.visible_diffuse = False; c.visible_glossy = False; c.visible_transmission = False
        show_ranges(c, [(f_on, f_off)]); out.append(c)
    return out
def kids(root): return [o for o in root.children_recursive if o.type == 'MESH']
outline('HouseA', kids(OB['LotA_House']), 0.10, '#5FF6FF', 392, 432)
outline('HouseB', kids(OB['LotB_House']), 0.10, '#5FF6FF', 462, 502)
lotE = OB['LotE']
# (lawn outline dropped: flat disc hull left a dark rim)
for l in ('LotE',):
    pass
carE = [o for o in OB if o.name.startswith('Car') and o.type == 'EMPTY' and o.parent == lotE]
if False: outline('CarE', kids(carE[0]), 0.05, '#FF5AC8', 745, 790)
mbE = [o for o in OB if o.name.startswith('Mailbox') and o.type == 'EMPTY' and o.parent == lotE]
if False: outline('MailE', kids(mbE[0]), 0.025, '#FFD84A', 780, 822)
outline('Pot', kids(OB['pot_enamel_01']), 0.008, '#FF9A3C', 975, 1020)
outline('TV', tvm, 0.012, '#5FF6FF', 1098, 1145)
outline('Family', fobjs, 0.012, '#FFD84A', 1758, 1806)
outline('Station', [o for o in bpy.data.collections['STATION'].all_objects if o.type == 'MESH' and max(o.dimensions) > 2.0], 0.25, '#5FF6FF', 2285, 2330)
outline('Home', [o for o in kids(OB['HomeHouse'])], 0.10, '#FFC34D', 2585, 2625)
outline('Door', [o for o in OB if o.name.startswith('HomeDoor') and o.type == 'MESH' and 'Knob' not in o.name], 0.012, '#FFD84A', 2648, 2690)
# ghost rim on the mother at "who died years ago" (pale cyan, 0.5 s)
outline('Ghost', [o for o in cw.objects if o.type == 'MESH' and any(k in o.name for k in ('Body', 'Shirt', 'Trousers', 'Hair'))], 0.008, '#A8F4FF', 2795, 2840, 6.0)

# Sh14 telephoto: hide the mint front-window frame/mullions so the line of sight is clear (f2353-2532)
hinv = HL.inverted(); bpy.context.view_layer.update()
for o in [o for o in bpy.data.collections['MINT'].all_objects if o.type == 'MESH']:
    bb = [hinv @ (o.matrix_world @ V(c)) for c in o.bound_box]
    if min(p.x for p in bb) > 3.05 and min(p.z for p in bb) < 3.05 and min(p.y for p in bb) > -2.2 and max(p.y for p in bb) < 1.5 and (max(p.x for p in bb) - min(p.x for p in bb)) < 0.6:
        if o.name.startswith('Cube_3_6'): continue           # keep the clear glass (his palm rests on it)
        show_ranges(o, [(1, 2130), (2533, FEND)])            # mullions/frame bars hidden while we look out (pillar blockers)
# lights that sit in camera view through the window / at the porch must not render as glowing rectangles
for _n in ('DissolveGlow', 'PorchKey', 'PorchFill', 'FaceLED'):
    _o = OB.get(_n)
    if _o: _o.visible_camera = False
# the clear window glass reflects the room's lights as white bars across the view out: no glass reflection while we look out
_g = bpy.data.materials.get('ClearGlass')
if _g:
    _mr = next(n for n in _g.node_tree.nodes if n.type == 'MAP_RANGE')
    for _f, _v in ((1, 0.12), (2130, 0.12), (2131, 0.0), (2532, 0.0), (2533, 0.12)):
        _mr.inputs['To Max'].default_value = _v; _mr.inputs['To Max'].keyframe_insert('default_value', frame=_f)
        _mr.inputs['To Min'].default_value = 0.01 if _v else 0.0; _mr.inputs['To Min'].keyframe_insert('default_value', frame=_f)
    for _fc in iter_fcurves(_g.node_tree.animation_data.action):
        for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
sc['ROOTK_DONE'] = 1
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cam.py')).read())
