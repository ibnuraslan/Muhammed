"""WTF-018 v201 build: blender -b --factory-startup --python build.py -- ASSETS_DIR RIG_BLEND REPO_BLENDER_DIR OUT.blend
Timed to the client VO (timing/WTF-018_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/WTF-018_PLAN.md.
Two sets joined by bubble wipes (the plan's fallback for the surface crossings): BOAT (origin, aqua sky, MAIN = the marine
scientist) and REEF (RF, bright aqua water dome, dolphin, bigeye-trevally school, hero fish, food cloud)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import mperf
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
AS, RIGB, REPO, OUT = [os.path.abspath(a) for a in A[:4]]
FEND = 1765
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
random.seed(18)

# ---------------- shots (film frames from VO word onsets) ; cuts are hidden by bubble wipes
# S1 boat hook 1-84 | S2 reef 85-997 (school, single out, chase, stress, vomit, stop, swallow) | S3 boat 998-1303 (11 tally)
# S4 reef 1304-1765 (dozens of small fish, the full-bellied trevally, loop to a new school)
SH = {1: (1, 84), 2: (85, 997), 3: (998, 1303), 4: (1304, FEND)}
WIPES = [(72, 96), (986, 1010), (1292, 1316)]
RF = V((2000, 0, 0))

C_BOAT = coll('BOAT'); C_REEF = coll('REEF'); C_CH = coll('CHAR'); C_FX = coll('FX')

# ================= WORLD: aqua sky, no clouds (boat set)
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (*srgb('#86e2ff'), 1)
ramp.color_ramp.elements[1].position = 0.64; ramp.color_ramp.elements[1].color = (*srgb('#0fa9ec'), 1)
L.new(ramp.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_BOAT.objects.link(sun)
sun.data.energy = 4.2; sun.data.color = srgb('#fff3dc'); sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(38), math.radians(-18), math.radians(-35))

# ================= BOAT SET
sea = bpy.data.meshes.new('Sea'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=60); bm.to_mesh(sea); bm.free()
SEA = bpy.data.objects.new('Sea', sea); C_BOAT.objects.link(SEA)
wv = SEA.modifiers.new('Waves', 'WAVE'); wv.height = 0.035; wv.width = 1.6; wv.speed = 0.012; wv.narrowness = 1.2; wv.use_cyclic = True
wv2 = SEA.modifiers.new('Waves2', 'WAVE'); wv2.height = 0.02; wv2.width = 0.9; wv2.speed = 0.02; wv2.start_position_x = 13; wv2.start_position_y = -7
SEA.modifiers.new('Smooth', 'SUBSURF').levels = 0
m = mat_basic('SeaWater', '#0aa6c9', rough=0.07); p = m.node_tree.nodes['Principled BSDF']
p.inputs['Specular IOR Level'].default_value = 0.22; p.inputs['Coat Weight'].default_value = 0.0
SEA.data.materials.append(m)
far = bpy.data.meshes.new('SeaFar'); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=900); bm.to_mesh(far); bm.free()
FAR = bpy.data.objects.new('SeaFar', far); C_BOAT.objects.link(FAR); FAR.location.z = -0.03; FAR.data.materials.append(m)

broot, bms = import_glb(f'{AS}/boat.glb', C_BOAT, 'BoatImp', 4.0)
BOAT = bake_root(broot, C_BOAT, 'Boat')
BOAT.location = (0, 0, 0.10)
for ms in BOAT.data.materials:          # stylised: clean white hull, softened wood
    if ms and ms.use_nodes:
        pp = ms.node_tree.nodes.get('Principled BSDF')
        if pp: pp.inputs['Roughness'].default_value = 0.45
bpy.context.view_layer.update()
def ray_down(x, y, z0=3.0, obj=None):
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, V((x, y, z0)), V((0, 0, -1)))
    return loc if ok else None
def bb(o):
    pts = [o.matrix_world @ V(c) for c in o.bound_box]
    return V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)])
bmn, bmx = bb(BOAT)
SEA.hide_set(True); FAR.hide_set(True); bpy.context.view_layer.update()
fl = ray_down(-0.05, -0.3); FLOOR = fl.z if fl else bmn.z + 0.12
gw = [ray_down(x, -0.3) for x in [bmx.x - 0.02 * i for i in range(1, 12)]]
GUNWALE = max([g.z for g in gw if g] or [bmx.z])
SEA.hide_set(False); FAR.hide_set(False)
print('BOAT', tuple(bmn), tuple(bmx), 'floor', FLOOR, 'gunwale', GUNWALE)
SEA.hide_set(True); FAR.hide_set(True); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
HX, HY = 0.0, 0.0
for yy in [i * 0.1 for i in range(-20, 21)]:
    h_ = sc.ray_cast(dg, V((3.0, yy, 0.0)), V((-1, 0, 0)))
    if h_[0] and h_[4] == BOAT: HX = max(HX, h_[1].x); HY = max(HY, abs(yy))
SEA.hide_set(False); FAR.hide_set(False)
print('HULL waterline half-sizes', HX, HY)
NN = m.node_tree.nodes; LL = m.node_tree.links; Pm = NN['Principled BSDF']; out = NN['Material Output']
geo = NN.new('ShaderNodeNewGeometry'); spm = NN.new('ShaderNodeSeparateXYZ'); LL.new(geo.outputs['Position'], spm.inputs[0])
def mth(op, a, b=None):
    n_ = NN.new('ShaderNodeMath'); n_.operation = op
    for k_, v_ in enumerate((a, b)):
        if v_ is None: continue
        if isinstance(v_, (int, float)): n_.inputs[k_].default_value = v_
        else: LL.new(v_, n_.inputs[k_])
    return n_.outputs[0]
ex = mth('POWER', mth('ABSOLUTE', mth('DIVIDE', spm.outputs['X'], HX * 0.96)), 2.6)
ey = mth('POWER', mth('ABSOLUTE', mth('DIVIDE', spm.outputs['Y'], HY * 0.97)), 2.6)
inside = mth('LESS_THAN', mth('ADD', ex, ey), 1.0)
trm = NN.new('ShaderNodeBsdfTransparent'); mxm = NN.new('ShaderNodeMixShader')
LL.new(inside, mxm.inputs[0]); LL.new(Pm.outputs[0], mxm.inputs[1]); LL.new(trm.outputs[0], mxm.inputs[2]); LL.new(mxm.outputs[0], out.inputs[0])

# logo on the +X hull side (camera side in S3)
def logo_decal(name, img_path, center, normal, width, coll_, up=V((0, 0, 1))):
    img = bpy.data.images.load(img_path, check_existing=True)
    asp = img.size[1] / img.size[0]
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bm.to_mesh(me); bm.free()
    me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; me.uv_layers[0].data[li].uv = (v.x + 0.5, v.y + 0.5)
    o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    o.scale = (width, width * asp, 1)
    z = V(normal).normalized(); x = up.cross(z).normalized(); y = z.cross(x)
    o.matrix_world = Matrix.Translation(center) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Diagonal((width, width * asp, 1, 1))
    mt = bpy.data.materials.new(name + '_M'); mt.use_nodes = True; NN = mt.node_tree.nodes; LL = mt.node_tree.links
    t = NN.new('ShaderNodeTexImage'); t.image = img; P = NN['Principled BSDF']
    LL.new(t.outputs['Color'], P.inputs['Base Color']); LL.new(t.outputs['Alpha'], P.inputs['Alpha']); P.inputs['Roughness'].default_value = 0.5
    mt.blend_method = 'HASHED' if hasattr(mt, 'blend_method') else None
    o.data.materials.append(mt); o.visible_shadow = False
    return o
dg = bpy.context.evaluated_depsgraph_get()
hit = sc.ray_cast(dg, V((3.0, 0.55, GUNWALE - 0.17)), V((-1, 0, 0)))
if hit[0]:
    LOGO = logo_decal('Logo_Hull', f'{REPO}/assets/brand/DaKrasFilms_logo_dark.png', hit[1] + hit[2] * 0.006, hit[2], 0.62, C_BOAT)
    print('LOGO at', tuple(hit[1]), tuple(hit[2]))

# ================= MAIN (marine scientist, stands in the boat facing +X = the water)
MR, MRIG, MBODY, MC = append_char(RIGB, 'Main', C_CH, 'MAIN_ROOT')
for o in list(MC.objects):
    if o.type == 'EMPTY' and o.name.startswith('MAIN_ROOT.'): bpy.data.objects.remove(o)
MRIG.animation_data_clear()
for o in MC.objects:
    if o.type == 'MESH' and o.data.shape_keys: o.data.shape_keys.animation_data_clear()
for pb in MRIG.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for k in MBODY.data.shape_keys.key_blocks[1:]: k.value = 0
hm = bpy.data.materials.get('Main_Hair')
MX = bmx.x - 0.42; MY = -0.25
MR.location = (MX, MY, FLOOR)
mperf.palm_info(MRIG)
T = add_ik(MRIG, C_CH, 'M')
Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def body(f, rots, off=(0, 0, 0)): mperf.key_body(MRIG, f, rots, off)
def shoulder(s):
    bpy.context.view_layer.update(); return MRIG.matrix_world @ MRIG.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
LOOKDOWN = lambda b=10, h=18, t=0: [('Hips', Y, b), ('LeftUpLeg', Y, -b), ('RightUpLeg', Y, -b), ('Spine', Y, 4), ('Spine1', Y, 3), ('Neck', Y, 6),
                                    ('Head', Y, h), ('Neck', Z, t * 0.4), ('Head', Z, t * 0.6)]
STAND = lambda look=0.0, tilt=0.0: [('Spine1', Y, 2), ('Spine2', Z, look * 0.25), ('Neck', Z, look * 0.35), ('Head', Z, look * 0.4), ('Head', Y, tilt)]
# S1 (1-84): leans over the gunwale, points at the dolphin below, head turns to camera with wide eyes
body(1, LOOKDOWN(12, 12, -10)); body(20, LOOKDOWN(14, 6, -24)); body(40, LOOKDOWN(14, 3, -28)); body(60, LOOKDOWN(12, 8, -22)); body(84, LOOKDOWN(10, 14, -10)); body(100, LOOKDOWN(8, 12, -8))
# S3 (998-1303): looks at the tablet (left, +Y), nods, fist pump on "eleven", grins at camera
for k_, f_ in enumerate(range(990, 1186, 20)):
    body(f_, STAND(26 + 6 * (k_ % 2), 8 + 7 * (k_ % 2)), (0, 0.016 * (1 if k_ % 4 < 2 else -1), 0))
body(1186, STAND(22, 6)); body(1205, STAND(4, -6)); body(1232, STAND(-12, -4)); body(1262, STAND(-16, -2)); body(1303, STAND(-14, 0))
WATER = V((MX + 2.4, MY - 1.3, 0.35))
POINT_T = V((MX + 2.3, MY + 1.3, 0.3))     # S1: LEFT arm points forward-left, in profile to the camera
def point_at(f, tgt, reach=0.56):
    bpy.context.scene.frame_set(f); sh = shoulder('L'); d = (V(tgt) - sh).normalized()
    M = mperf.hand_rot('L', d, V((0, 0, -1)))
    key_ik_m(T, 'L', f, sh + d * reach, M, sh + V((-0.3, 0.35, -0.2)))
def hang(s, f, fwd=0.04):
    bpy.context.scene.frame_set(f); sh = shoulder(s); side = 1 if s == 'L' else -1
    M = mperf.hand_rot(s, V((0.1, 0, -1)), V((0, -side, 0)))
    key_ik_m(T, s, f, sh + V((fwd, side * 0.07, -0.52)), M, sh + V((-0.35, side * 0.25, -0.25)))
def fist_up(f, h=0.34):
    bpy.context.scene.frame_set(f); sh = shoulder('R')
    M = mperf.hand_rot('R', V((0.15, -0.1, 1)), V((-0.2, 1, 0)))
    key_ik_m(T, 'R', f, sh + V((0.16, -0.24, h)), M, sh + V((0.05, -0.45, -0.25)))
for f, r in ((1, 0.5), (14, 0.6), (30, 0.57), (52, 0.6), (84, 0.58), (100, 0.58)):
    point_at(f, POINT_T, r)
for f in (1, 40, 84, 100): hang('R', f)
grip(MRIG, 1, 'L', 'point'); grip(MRIG, 1, 'R', 'relaxed')
for f in (990, 1060, 1150, 1185): hang('R', f); hang('L', f)
fist_up(1203, 0.30); fist_up(1214, 0.20); fist_up(1226, 0.36); fist_up(1240, 0.28)
for f in (1262, 1303): hang('R', f, 0.06)
for f in (1205, 1262, 1303): hang('L', f)
grip(MRIG, 990, 'R', 'relaxed'); grip(MRIG, 990, 'L', 'relaxed'); grip(MRIG, 1196, 'R', 'fist'); grip(MRIG, 1250, 'R', 'fist'); grip(MRIG, 1262, 'R', 'relaxed')
set_interp(MRIG, 'BEZIER')
for s in 'LR':
    for o in T[s][:2]: set_interp(o, 'BEZIER')
FB = [(2, 'eyeswide', 5), (26, 'disbelief', 6), (56, 'eyeswide', 8),
      (992, 'focus', 6), (1020, 'squint', 8), (1050, 'eyeswide', 6), (1100, 'think', 8), (1140, 'eyeswide', 6), (1170, 'surprise', 6),
      (1198, 'delight', 5), (1215, 'laugh', 6), (1240, 'grin', 6), (1270, 'proud', 8)]
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.6, vv * 1.5) for kk, vv in v.items()}
face_beats(MBODY, FB, FEND)
blinks(MBODY, [36, 1000, 1075, 1160, 1255, 1290])
JAW = MRIG.pose.bones['mixamorig:Jaw']; JAW.rotation_mode = 'QUATERNION'
for f, d in ((1, 0), (18, 3), (40, 1), (60, 2), (84, 1), (998, 0), (1120, 1), (1200, 2), (1212, 9), (1226, 5), (1240, 8), (1262, 4), (1303, 3)):
    JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAW.keyframe_insert('rotation_quaternion', frame=f)
for o in MC.objects:
    if o.type == 'MESH': show_ranges(o, [(1, 84), (998, 1303)])

fl_ = bpy.data.lights.new('B_Fill', 'AREA'); fl_.energy = 220; fl_.size = 2.0; fl_.color = srgb('#fff4e6')
FLO = bpy.data.objects.new('B_Fill', fl_); C_BOAT.objects.link(FLO); FLO.location = (MX + 3.0, MY - 2.0, FLOOR + 2.4)
FLO.rotation_euler = (V((MX, MY, FLOOR + 1.4)) - FLO.location).to_track_quat('-Z', 'Y').to_euler()
# ================= TABLET on a gunwale pole (no hand contact), 11 tally marks
TAB_C = V((MX + 0.42, MY + 0.52, FLOOR + 1.22))
TN = V((0.25, -0.97, 0.18)).normalized()
def oriented(o, center, nrm):
    z = nrm.normalized(); x = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
    o.matrix_world = Matrix.Translation(center) @ Matrix((x, y, z)).transposed().to_4x4()
tme = bpy.data.meshes.new('Tablet'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(tme); bm.free()
TAB = bpy.data.objects.new('Tablet', tme); C_BOAT.objects.link(TAB); oriented(TAB, TAB_C, TN)
TAB.scale = (0.30, 0.21, 0.016); bev = TAB.modifiers.new('B', 'BEVEL'); bev.width = 0.012; bev.segments = 3
TAB.data.materials.append(mat_basic('TabletBody', '#1d2b36', rough=0.35))
sme = bpy.data.meshes.new('Screen'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bm.to_mesh(sme); bm.free()
SCR = bpy.data.objects.new('Screen', sme); C_BOAT.objects.link(SCR); oriented(SCR, TAB_C + TN * 0.0085, TN); SCR.scale = (0.27, 0.18, 1)
SCR.data.materials.append(emit_mat('ScreenGlow', '#e9fbff', 2.2))
pole_me = bpy.data.meshes.new('Pole'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.016, radius2=0.016, depth=1); bm.to_mesh(pole_me); bm.free()
POLE = bpy.data.objects.new('Pole', pole_me); C_BOAT.objects.link(POLE)
pb0 = V((TAB_C.x + 0.04, TAB_C.y + 0.03, GUNWALE - 0.02)); pb1 = TAB_C - TN * 0.02
POLE.location = (pb0 + pb1) / 2; POLE.rotation_euler = (pb1 - pb0).to_track_quat('Z', 'Y').to_euler(); POLE.scale.z = (pb1 - pb0).length
POLE.data.materials.append(mat_basic('PoleMetal', '#c9d3da', rough=0.3, metal=0.9))
clamp = bpy.data.objects.new('Clamp', tme); C_BOAT.objects.link(clamp); clamp.location = pb0; clamp.scale = (0.08, 0.09, 0.07); clamp.data = tme
clamp.data.materials.append(mat_basic('PoleMetal', '#c9d3da'))
# tally marks: |||| + slash, twice, then one more (frames on the VO: "documented" .. "eleven" f1202)
TALLY_F = [1036, 1052, 1068, 1084, 1102, 1120, 1136, 1150, 1164, 1182, 1202]
tmat = emit_mat('TallyInk', '#0b5d8f', 1.2); tmat_hot = emit_mat('TallyHot', '#ff8a1f', 3.0)
xr = V((0, 0, 1)).cross(TN).normalized(); yr = TN.cross(xr)
def bar(name, cx, cy, length, ang, width=0.011, mat=tmat):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_BOAT.objects.link(o)
    c = TAB_C + TN * 0.0095 + xr * cx + yr * cy
    R = Matrix((xr, yr, TN)).transposed() @ Matrix.Rotation(math.radians(ang), 3, 'Z')
    o.matrix_world = Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((width, length, 0.002, 1))
    o.data.materials.append(mat); return o
marks = []
for g in range(2):
    gx = -0.085 + g * 0.095
    for i in range(4): marks.append(bar(f'Tally{g}_{i}', gx + i * 0.016, 0.0, 0.085, 0))
    marks.append(bar(f'Tally{g}_x', gx + 0.024, 0.0, 0.105, 62))
marks.append(bar('Tally11', 0.105, 0.0, 0.085, 0, mat=tmat_hot))
for o, f in zip(marks, TALLY_F):
    show_ranges(o, [(f, 1303)])
    o.keyframe_insert('scale', frame=f + 6); s0 = o.scale.copy(); o.scale = (s0.x * 1.6, s0.y * 1.35, s0.z); o.keyframe_insert('scale', frame=f + 1)
    o.scale = s0; o.keyframe_insert('scale', frame=f + 6)
for o in [TAB, SCR, POLE, clamp]: show_ranges(o, [(990, 1303)])

# ================= REEF SET at RF
def tex_noise(N, L, scale=4.0, detail=3.0):
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; return n
# water dome (camera + bounce light, never casts shadows)
dome = bpy.data.meshes.new('Dome'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=70); bm.to_mesh(dome); bm.free()
DOME = bpy.data.objects.new('WaterDome', dome); C_REEF.objects.link(DOME); DOME.location = RF + V((0, 0, 4))
for poly in DOME.data.polygons: poly.use_smooth = True
dm = bpy.data.materials.new('WaterDome'); dm.use_nodes = True; NN = dm.node_tree.nodes; LL = dm.node_tree.links
for n in list(NN):
    if n.type == 'BSDF_PRINCIPLED': NN.remove(n)
tcd = NN.new('ShaderNodeTexCoord'); sp = NN.new('ShaderNodeSeparateXYZ'); LL.new(tcd.outputs['Object'], sp.inputs[0])
mr = NN.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -30; mr.inputs['From Max'].default_value = 60; LL.new(sp.outputs['Z'], mr.inputs['Value'])
rp = NN.new('ShaderNodeValToRGB'); LL.new(mr.outputs[0], rp.inputs[0])
rp.color_ramp.elements[0].position = 0.12; rp.color_ramp.elements[0].color = (*srgb('#2ab3e3'), 1)
rp.color_ramp.elements[1].position = 0.36; rp.color_ramp.elements[1].color = (*srgb('#7fe9ff'), 1)
e = rp.color_ramp.elements.new(0.5); e.color = (*srgb('#a6f2ff'), 1)
em = NN.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; LL.new(rp.outputs[0], em.inputs['Color'])
LL.new(em.outputs[0], NN['Material Output'].inputs[0]); DOME.data.materials.append(dm); DOME.visible_shadow = False
# sea floor: displaced sand with animated caustic light
fme = bpy.data.meshes.new('SeaFloor'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=160, y_segments=160, size=45); bm.to_mesh(fme); bm.free()
FLOORO = bpy.data.objects.new('SeaFloor', fme); C_REEF.objects.link(FLOORO); FLOORO.location = RF
tx = bpy.data.textures.new('SandDisp', 'CLOUDS'); tx.noise_scale = 3.2
dmod = FLOORO.modifiers.new('Disp', 'DISPLACE'); dmod.texture = tx; dmod.strength = 0.9; dmod.mid_level = 0.5
for poly in fme.polygons: poly.use_smooth = True
sm = bpy.data.materials.new('Sand'); sm.use_nodes = True; NN = sm.node_tree.nodes; LL = sm.node_tree.links; P = NN['Principled BSDF']
tcs = NN.new('ShaderNodeTexCoord')
vor = NN.new('ShaderNodeTexVoronoi'); vor.voronoi_dimensions = '4D'; vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 1.5
LL.new(tcs.outputs['Object'], vor.inputs['Vector'])
vor.inputs['W'].default_value = 0.0; vor.inputs['W'].keyframe_insert('default_value', frame=1)
vor.inputs['W'].default_value = 1765 * 0.012; vor.inputs['W'].keyframe_insert('default_value', frame=1765)
set_interp(sm.node_tree, 'LINEAR')
cr = NN.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.09
cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0; LL.new(vor.outputs['Distance'], cr.inputs['Value'])
nz = tex_noise(NN, LL, 2.0, 4); LL.new(tcs.outputs['Object'], nz.inputs['Vector'])
mx = NN.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb('#e8c48a'), 1); mx.inputs[7].default_value = (*srgb('#f7dfb0'), 1)
LL.new(nz.outputs['Fac'], mx.inputs['Factor'])
ca = NN.new('ShaderNodeMix'); ca.data_type = 'RGBA'; ca.blend_type = 'ADD'; ca.inputs[7].default_value = (*srgb('#bff8ff'), 1)
cm_ = NN.new('ShaderNodeMath'); cm_.operation = 'MULTIPLY'; cm_.inputs[1].default_value = 0.45; LL.new(cr.outputs[0], cm_.inputs[0])
LL.new(cm_.outputs[0], ca.inputs['Factor']); LL.new(mx.outputs[2], ca.inputs[6])
cdat = NN.new('ShaderNodeCameraData'); fr = NN.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 7; fr.inputs['From Max'].default_value = 34
fr.inputs['To Max'].default_value = 0.85; LL.new(cdat.outputs['View Distance'], fr.inputs['Value'])
fog = NN.new('ShaderNodeMix'); fog.data_type = 'RGBA'; fog.inputs[7].default_value = (*srgb('#5fd3f0'), 1); LL.new(fr.outputs[0], fog.inputs['Factor'])
LL.new(ca.outputs[2], fog.inputs[6]); LL.new(fog.outputs[2], P.inputs['Base Color'])
P.inputs['Roughness'].default_value = 0.8
bmp = NN.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25; nz2 = tex_noise(NN, LL, 40, 2); LL.new(tcs.outputs['Object'], nz2.inputs['Vector'])
LL.new(nz2.outputs['Fac'], bmp.inputs['Height']); LL.new(bmp.outputs['Normal'], P.inputs['Normal'])
FLOORO.data.materials.append(sm)
# surface seen from below (bright rippling ceiling), and the boat hull above (S4 ending)
sfm = bpy.data.meshes.new('SurfaceBelow'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=160); bm.to_mesh(sfm); bm.free()
SURF = bpy.data.objects.new('SurfaceBelow', sfm); C_REEF.objects.link(SURF); SURF.location = RF + V((0, 0, 13)); SURF.visible_shadow = False
um = bpy.data.materials.new('SurfaceBelow'); um.use_nodes = True; NN = um.node_tree.nodes; LL = um.node_tree.links
for n in list(NN):
    if n.type == 'BSDF_PRINCIPLED': NN.remove(n)
tcu = NN.new('ShaderNodeTexCoord'); vu = NN.new('ShaderNodeTexVoronoi'); vu.voronoi_dimensions = '4D'; vu.feature = 'DISTANCE_TO_EDGE'; vu.inputs['Scale'].default_value = 0.22
LL.new(tcu.outputs['Object'], vu.inputs['Vector'])
vu.inputs['W'].default_value = 0; vu.inputs['W'].keyframe_insert('default_value', frame=1); vu.inputs['W'].default_value = 18; vu.inputs['W'].keyframe_insert('default_value', frame=1765)
set_interp(um.node_tree, 'LINEAR')
ur = NN.new('ShaderNodeValToRGB'); ur.color_ramp.elements[0].position = 0.0; ur.color_ramp.elements[0].color = (*srgb('#d2faff'), 1)
ur.color_ramp.elements[1].position = 0.018; ur.color_ramp.elements[1].color = (*srgb('#a6f3ff'), 1); LL.new(vu.outputs['Distance'], ur.inputs[0])
eu = NN.new('ShaderNodeEmission'); eu.inputs['Strength'].default_value = 1.3; LL.new(ur.outputs[0], eu.inputs['Color']); LL.new(eu.outputs[0], NN['Material Output'].inputs[0])
SURF.data.materials.append(um)
# reef dressing: rock arch + scattered corals (recoloured, saturated)
rroot, _ = import_glb(f'{AS}/rock.glb', C_REEF, 'RockImp', 5.5)
ROCK = bake_root(rroot, C_REEF, 'RockArch'); ROCK.location = RF + V((8.0, -8.0, 0.9)); ROCK.rotation_euler.z = 0.4
rk = mat_basic('Rock', '#8a7a8f', rough=0.7)
ROCK.data.materials.clear(); ROCK.data.materials.append(rk)
CORALS = {}
for n, sz in (('coral_red', 1.1), ('coral_red2', 0.9), ('coral_tube', 1.0), ('coral_brain', 0.8)):
    r0, _ = import_glb(f'{AS}/{n}.glb', C_REEF, n + 'Imp', sz)
    o = bake_root(r0, C_REEF, 'SRC_' + n); o.location = RF + V((0, 0, -50)); CORALS[n] = o
    o.hide_render = True; o.hide_viewport = True
COLS = ['#ff3d6e', '#ff7a2f', '#b44dff', '#ffd23a', '#ff5bd1', '#2fe0c3', '#ff4b3a']
cmat = [mat_basic(f'Coral_{i}', c, rough=0.5) for i, c in enumerate(COLS)]
def scatter(n, area, avoid=None):
    out = []
    for i in range(n):
        for _ in range(30):
            x = random.uniform(-area, area); y = random.uniform(-area * 0.6, area * 1.2)
            if avoid and any((V((x, y)) - V(a)).length < r for a, r in avoid): continue
            break
        out.append((x, y))
    return out
CPOS = scatter(170, 24) + [(x_ + random.choice((-1, 1)) * random.uniform(1.6, 4.5), y_ + random.uniform(-1, 1)) for x_, y_ in [(0.5 * k / 6, 1.6 * k / 6) for k in range(0, 0)]]
CPOS += [(px + random.choice((-1, 1)) * random.uniform(1.8, 5.0), py + random.uniform(-1.5, 1.5)) for px, py in [(-6 + 18 * k / 60, -4 + 26 * k / 60) for k in range(60)]]
for i, (x, y) in enumerate(CPOS):
    src = random.choice(list(CORALS.values()))
    o = bpy.data.objects.new(f'Coral{i:03d}', src.data.copy() if i < 7 else src.data); C_REEF.objects.link(o)
    s = random.uniform(0.6, 1.9); o.scale = (s, s, s); o.rotation_euler.z = random.uniform(0, 6.28)
    g = ray_down(RF.x + x, RF.y + y, 8.0); o.location = (RF.x + x, RF.y + y, (g.z if g else RF.z) - 0.05)
    o.data.materials.clear() if i < 7 else None
    if i < 7: o.data.materials.append(cmat[i])
    else:
        o.material_slots[0].link = 'OBJECT' if o.material_slots else None
        if o.material_slots: o.material_slots[0].material = cmat[i % len(cmat)]
# seagrass tufts (curved blades)
gm = mat_basic('Seagrass', '#37c94f', rough=0.5)
def blade_mesh():
    me = bpy.data.meshes.new('Blade'); bm = bmesh.new(); prev = None
    for k in range(6):
        t = k / 5; w_ = 0.025 * (1 - t * 0.8); x = 0.12 * t * t; z = 0.55 * t
        a = bm.verts.new((x, -w_, z)); b = bm.verts.new((x, w_, z))
        if prev: bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    bm.to_mesh(me); bm.free(); return me
bme = blade_mesh()
for i, (x, y) in enumerate(scatter(90, 22)):
    for j in range(5):
        o = bpy.data.objects.new(f'Grass{i}_{j}', bme); C_REEF.objects.link(o)
        g = ray_down(RF.x + x, RF.y + y, 8.0); z0 = (g.z if g else RF.z) - 0.02
        o.location = (RF.x + x + random.uniform(-0.1, 0.1), RF.y + y + random.uniform(-0.1, 0.1), z0)
        o.rotation_euler = (0, 0, random.uniform(0, 6.28)); s = random.uniform(0.7, 1.6); o.scale = (s, s, s)
        if j == 0 and i < 1: o.data.materials.append(gm)
        wvg = o.modifiers.new('Sway', 'WAVE'); wvg.use_x = True; wvg.use_y = False; wvg.height = 0.02; wvg.width = 0.6; wvg.speed = 0.01; wvg.use_cyclic = True
        wvg.time_offset = random.uniform(0, 60)
# reef lights: the shared sun + a soft top area (sun shafts look), a cool fill
def area(name, energy, size, loc, tgt, col='#ffffff', C=C_REEF):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col)
    o = bpy.data.objects.new(name, l); C.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('R_Top', 9000, 30, RF + V((0, 0, 18)), RF, '#e9fbff')
area('R_Fill', 2500, 20, RF + V((0, -22, 6)), RF + V((0, 0, 3)), '#bfefff')

# ================= ANIMALS
def wave_fish(o, L_, amp=0.05, speed=None, off=0.0):
    w_ = o.modifiers.new('Swim', 'WAVE'); w_.use_normal = False; w_.use_x = False; w_.use_y = True; w_.use_cyclic = True
    w_.height = amp * L_; w_.width = L_ * 0.55; w_.narrowness = 1.0; w_.speed = speed if speed else L_ * 0.03; w_.time_offset = off
    w_.vertex_group = 'tail'; return w_
# fish mesh: sardine (Drake, CC-BY) recoloured as a bigeye trevally: head +Y, up = local X, lateral = local Z (for the Wave swim)
froot, _ = import_glb(f'{AS}/sardine.glb', C_REEF, 'FishImp', 1.0, ground=False)
FISH = bake_root(froot, C_REEF, 'SRC_Fish')
FISH.data.transform(Matrix.Rotation(math.radians(-90), 4, 'Y'))   # +Z (up) -> +X, +X (side) -> -Z... lateral now on Z
FISH.location = RF + V((0, 0, -60)); FISH.hide_render = True; FISH.hide_viewport = True
ys = [v.co.y for v in FISH.data.vertices]; y0, y1 = min(ys), max(ys)
vg = FISH.vertex_groups.new(name='tail')
for v in FISH.data.vertices:
    t = (y1 - v.co.y) / (y1 - y0); vg.add([v.index], max(0.0, min(1.0, (t - 0.25) / 0.75)) ** 1.6, 'REPLACE')
fm = FISH.data.materials[0]
if fm and fm.use_nodes:
    P = fm.node_tree.nodes.get('Principled BSDF')
    if P:
        P.inputs['Roughness'].default_value = 0.3; P.inputs['Metallic'].default_value = 0.35
        lk = [l for l in fm.node_tree.links if l.to_node == P and l.to_socket.name == 'Base Color']
        if lk:
            hs = fm.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.7; hs.inputs['Value'].default_value = 1.35
            fm.node_tree.links.new(lk[0].from_socket, hs.inputs['Color']); fm.node_tree.links.new(hs.outputs[0], P.inputs['Base Color'])
FLEN = 0.45
def fish_obj(name, length, coll_=C_REEF, mat=None):
    o = bpy.data.objects.new(name, FISH.data); coll_.objects.link(o); s = length / (y1 - y0); o.scale = (s, s, s)
    o.rotation_mode = 'QUATERNION'
    if mat:
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    return o
# hero trevally: own material copy with a keyed emission pulse ("one", "stressed") and a slightly golden tint
hmat = fm.copy(); hmat.name = 'HeroFish'
HP = hmat.node_tree.nodes['Principled BSDF']; HP.inputs['Emission Color'].default_value = (*srgb('#ffb347'), 1)
def hero_glow(f, v):
    HP.inputs['Emission Strength'].default_value = v; HP.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
for f, v in ((1, 0), (176, 0), (184, 0.9), (205, 0.6), (228, 0), (462, 0), (470, 0.7), (500, 0.4), (512, 0), (1712, 0), (1724, 0.8), (1765, 0.5)):
    hero_glow(f, v)
HERO = fish_obj('HeroFish', 0.55, mat=hmat); hw = wave_fish(HERO, 0.55, 0.06)
# dolphin (popcornbag, CC-BY): rigged Swim loop through an NLA strip
droot, dms = import_glb(f'{AS}/dolphin2.glb', C_REEF, 'Dolphin', 2.6, ground=False)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
dms = [o for o in droot.children_recursive if o.type == 'MESH']
DARM = [o for o in droot.children_recursive if o.type == 'ARMATURE'][0]
act = DARM.animation_data.action if DARM.animation_data else bpy.data.actions.get('Swim')
DARM.animation_data_create(); DARM.animation_data.action = None
tr = DARM.animation_data.nla_tracks.new(); st = tr.strips.new('Swim', 1, act); st.repeat = 60; st.scale = 1.0
DOL = droot; DOL.rotation_mode = 'QUATERNION'
for o in dms:
    for ms in o.data.materials:
        if ms and ms.use_nodes and 'Body' in ms.name:
            pp = ms.node_tree.nodes.get('Principled BSDF')
            if pp: pp.inputs['Roughness'].default_value = 0.32; pp.inputs['Coat Weight'].default_value = 0.4
DLEN = 2.6
# ---- path helper: PCHIP through (frame, pos) keys, orientation from velocity; head axis per model
def bake_path(o, keys, fa, fb, head='Y', up='Z', step=2, look=None, bank=0.0):
    fs = [k[0] for k in keys]; fx = [pchip(fs, [k[1][i] for k in keys]) for i in range(3)]
    pos = lambda f: V([g(f) for g in fx])
    last = None
    for f in list(range(fa, fb + 1, step)) + ([fb] if (fb - fa) % step else []):
        p = pos(f); d = pos(f + 2) - pos(f - 2)
        if look and look(f) is not None: d = look(f)
        if d.length < 1e-4: d = last if last is not None else V((0, -1, 0))
        last = d
        q = d.to_track_quat(head, up)
        if bank:
            q = q @ Quaternion(V((0, 1, 0)) if head in ('Y', '-Y') else V((0, 0, 1)), 0)
        o.location = p; o.rotation_quaternion = q
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    return pos
R = lambda x, y, z: RF + V((x, y, z))
# DOLPHIN path (S2 reef 85-997; S4 1304-1765)
DK2 = [(60, R(-9, -2.0, 5.0)), (100, R(-6.0, -1.2, 4.2)), (140, R(-3.8, -0.4, 3.6)), (168, R(-2.4, 0.2, 3.3)), (195, R(-1.0, 0.7, 3.1)),
       (222, R(0.6, 1.6, 2.8)), (262, R(2.4, 3.8, 2.4)), (300, R(1.0, 6.2, 2.2)), (340, R(3.2, 8.4, 2.6)), (370, R(5.4, 10.6, 2.8)),
       (420, R(7.0, 13.2, 2.9)), (470, R(8.6, 15.4, 3.0)), (520, R(9.6, 16.6, 3.1)), (560, R(9.85, 17.0, 3.15)), (620, R(9.95, 17.15, 3.2)),
       (700, R(10.0, 17.2, 3.25)), (760, R(10.0, 17.25, 3.3)), (830, R(10.05, 17.3, 3.3)), (887, R(10.3, 17.8, 3.3)),
       (930, R(10.9, 19.1, 3.3)), (970, R(11.5, 20.4, 3.3)), (1010, R(12.0, 21.6, 3.3))]
def dol_look(f):
    if 640 <= f <= 880:      # brakes and hovers, turning to face the cloud
        t = min(1, max(0, (f - 640) / 240)); a = math.radians(-10 + 40 * math.sin(t * math.pi))
        return V((math.sin(a) * 0.4, 1, -0.05))
    return None
dpos2 = bake_path(DOL, DK2, 60, 1010, head='-Y', look=dol_look)
DK4 = [(1290, R(-9, -6, 4.2)), (1320, R(-6.5, -4.6, 3.8)), (1350, R(-4.0, -4.2, 3.0)), (1380, R(-2.2, -2.2, 3.6)), (1410, R(-0.2, -2.8, 3.1)),
       (1440, R(1.4, -1.2, 3.5)), (1470, R(2.6, -2.0, 3.0)), (1500, R(3.4, -0.8, 3.2)), (1560, R(3.0, 1.2, 3.6)), (1620, R(1.6, 3.0, 3.8)),
       (1680, R(0.2, 4.8, 3.8)), (1740, R(-1.4, 6.8, 3.9)), (1790, R(-2.6, 8.4, 4.0))]
dpos4 = bake_path(DOL, DK4, 1290, 1790, head='-Y')
DOL.keyframe_insert('location', frame=1011); DOL.keyframe_insert('location', frame=1289)
set_interp(DOL, 'LINEAR')
def mouth(f):
    sc.frame_set(f); bpy.context.view_layer.update(); M = DOL.matrix_world
    return M.translation + (M.to_3x3() @ V((0, -1, 0))).normalized() * DLEN * 0.46
for o in [DOL] + list(DOL.children_recursive):
    if o.type == 'MESH': show_ranges(o, [(85, 997), (1304, FEND)])
# HERO fish path: in the school until "one" (f179), then singled out, zig-zag chase, stress, vomit at f524, darts away
HK = [(85, R(0.4, 0.9, 3.2)), (140, R(0.2, 1.1, 3.1)), (179, R(0.5, 1.4, 3.0)), (200, R(1.3, 2.1, 2.9)), (222, R(2.2, 3.0, 2.7)),
      (245, R(3.6, 4.6, 2.5)), (270, R(2.6, 6.4, 2.3)), (300, R(3.0, 8.4, 2.5)), (330, R(5.0, 9.8, 2.7)), (365, R(6.4, 12.0, 2.9)),
      (410, R(8.2, 14.2, 3.0)), (460, R(9.6, 16.2, 3.1)), (505, R(10.8, 17.8, 3.2)), (524, R(11.2, 18.4, 3.25)), (560, R(11.5, 19.0, 3.3)),
      (640, R(11.8, 19.8, 3.4)), (680, R(12.4, 20.6, 3.5)), (720, R(14.6, 22.4, 3.9)), (760, R(18.0, 25.0, 4.4))]
def hero_look(f):
    if 524 <= f <= 640: return V((0.3, 1, 0.05))     # recoils and hangs, mouth toward the cloud
    return None
hpos = bake_path(HERO, HK, 85, 760, head='Y', up='X', look=hero_look)
# S4 the full-bellied trevally swims past the camera (belly scaled), from the left
HK4 = [(1490, R(-3.2, 1.0, 3.2)), (1560, R(-1.4, 1.6, 3.3)), (1640, R(0.4, 2.0, 3.4)), (1720, R(2.2, 2.6, 3.5)), (1780, R(3.6, 3.0, 3.6))]
bake_path(HERO, HK4, 1490, 1780, head='Y', up='X')
HERO.keyframe_insert('location', frame=761); HERO.keyframe_insert('location', frame=1489)
show_ranges(HERO, [(85, 760), (1490, FEND)])
# belly swell (stress, f470-520) then deflate after the burst; full belly in S4.  Fish local: up = X -> belly = -X; scale X/Z
s0 = HERO.scale.copy()
def hscale(f, bx, bz=None):
    HERO.scale = (s0.x * bx, s0.y, s0.z * (bz if bz else bx)); HERO.keyframe_insert('scale', frame=f)
for f, b in ((85, 1.0), (468, 1.0), (490, 1.12), (505, 1.2), (518, 1.28), (524, 1.05), (532, 1.0), (1480, 1.0), (1490, 1.3), (FEND, 1.3)):
    hscale(f, b, 1.0 + (b - 1) * 1.4)
# trembling (stressed): small fast roll jitter 440-520 on a child-free approach: offset keys on the wave amplitude + speed
for f, a, sp in ((85, 0.06, 0.016), (222, 0.06, 0.03), (440, 0.07, 0.034), (470, 0.11, 0.05), (520, 0.12, 0.055), (560, 0.05, 0.012), (680, 0.08, 0.04), (760, 0.06, 0.03),
                 (1490, 0.05, 0.012)):
    hw.height = a * 0.55; hw.speed = sp; hw.keyframe_insert('height', frame=f); hw.keyframe_insert('speed', frame=f)
# SCHOOL: 110 trevallies milling, parting around the dolphin (S2 85-330), and a NEW school for the loop ending (S4 1560-1765)
SCH = []
def school_center(f):
    if f < 1000: return R(0.6 + 0.004 * (f - 85), 0.6, 3.2 + 0.4 * math.sin(f / 90))
    return R(-2.0 + 0.006 * (f - 1560), 9.0, 4.2 + 0.3 * math.sin(f / 80))
NS = 160
offs = []
for i in range(NS):
    while True:
        v = V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        if v.length <= 1: break
    offs.append(V((v.x * 2.4, v.y * 1.6, v.z * 1.1)))
for i in range(NS):
    o = fish_obj(f'School{i:03d}', FLEN * random.uniform(0.85, 1.1)); wave_fish(o, FLEN, 0.06, off=random.uniform(0, 100)); SCH.append(o)
def school_bake(o, i, fa, fb, dpos, flee_r=3.2):
    ph = random.uniform(0, 6.28); om = random.uniform(0.010, 0.016) * random.choice((1, 1, 1, -1)) if False else random.uniform(0.010, 0.016)
    prev = None; P = []
    for f in range(fa, fb + 1, 2):
        c = school_center(f); a = ph + om * f; off = offs[i]
        p = c + V((off.x * math.cos(a) - off.y * math.sin(a), off.x * math.sin(a) + off.y * math.cos(a), off.z + 0.15 * math.sin(f / 30 + ph)))
        if dpos:
            dp = dpos(f); d = p - dp
            if d.length < flee_r: p = p + d.normalized() * (flee_r - d.length) * 1.4
        P.append((f, p))
    for k, (f, p) in enumerate(P):
        nxt = P[min(k + 1, len(P) - 1)][1]; pr = P[max(k - 1, 0)][1]; d = nxt - pr
        if d.length < 1e-4: d = V((0, 1, 0))
        o.location = p; o.rotation_quaternion = d.to_track_quat('Y', 'X'); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
for i, o in enumerate(SCH):
    school_bake(o, i, 85, 340, dpos2); school_bake(o, i, 1550, FEND, dpos4 if False else None)
    show_ranges(o, [(85, 340), (1550, FEND)])
# DOZENS of smaller fish (S4 1304-1500): 60 small sardines that scatter from the dolphin's lunges
SM = []
for i in range(90):
    o = fish_obj(f'Small{i:02d}', 0.24 * random.uniform(0.85, 1.15)); wave_fish(o, 0.16, 0.07, off=random.uniform(0, 100)); SM.append(o)
    c0 = R(-1.0, -2.6, 3.4); off = V((random.uniform(-1, 1) * 1.6, random.uniform(-1, 1) * 1.0, random.uniform(-1, 1) * 0.8))
    P = []
    for f in range(1296, 1512, 2):
        a = 0.03 * f + i
        p = c0 + off + V((0.25 * math.sin(a), 0.25 * math.cos(a), 0.1 * math.sin(a * 0.7)))
        dp = dpos4(f); d = p - dp
        if d.length < 2.2: p = p + d.normalized() * (2.2 - d.length) * 1.6
        P.append((f, p))
    for k, (f, p) in enumerate(P):
        d = P[min(k + 1, len(P) - 1)][1] - P[max(k - 1, 0)][1]
        if d.length < 1e-4: d = V((1, 0, 0))
        o.location = p; o.rotation_quaternion = d.to_track_quat('Y', 'X'); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    show_ranges(o, [(1304, 1510)])

# ================= THE FOOD CLOUD ("throws up everything it has recently eaten"): shrimp, tiny fish pieces, crumbs
def shrimp_mesh():
    me = bpy.data.meshes.new('Shrimp'); bm = bmesh.new(); rings = []
    for k in range(7):
        t = k / 6; a = t * 2.2; r = 0.012 * (1 - 0.7 * t) + 0.003
        c = V((math.sin(a) * 0.03, math.cos(a) * 0.03 - 0.03, 0))
        tan = V((math.cos(a), -math.sin(a), 0)); nrm = V((0, 0, 1)); b = tan.cross(nrm)
        ring = [bm.verts.new(c + (nrm * math.cos(j * 2 * math.pi / 6) + b * math.sin(j * 2 * math.pi / 6)) * r) for j in range(6)]
        rings.append(ring)
    for k in range(6):
        for j in range(6):
            bm.faces.new((rings[k][j], rings[k][(j + 1) % 6], rings[k + 1][(j + 1) % 6], rings[k + 1][j]))
    bmesh.ops.contextual_create(bm, geom=rings[0]); bmesh.ops.contextual_create(bm, geom=rings[-1])
    bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    return me
def crumb_mesh(seed):
    me = bpy.data.meshes.new('Crumb'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.014)
    rr = random.Random(seed)
    for v in bm.verts: v.co = V((v.co.x * rr.uniform(0.7, 1.4), v.co.y * rr.uniform(0.6, 1.2), v.co.z * rr.uniform(0.4, 0.8)))
    bm.to_mesh(me); bm.free(); return me
SHR = shrimp_mesh(); CRUMBS = [crumb_mesh(s) for s in range(4)]
bitm = [mat_basic('Bit_peach', '#ffab7a', rough=0.4, emit=0.15), mat_basic('Bit_orange', '#ff7f2a', rough=0.4, emit=0.15),
        mat_basic('Bit_pink', '#ff9a6a', rough=0.4, emit=0.15), mat_basic('Bit_cream', '#ffe2a8', rough=0.4, emit=0.12)]
SHR.materials.append(bitm[2])
for k, cm in enumerate(CRUMBS): cm.materials.append(bitm[k % 4])
NB = 210; BITS = []
VOM_F = 524
def hero_mouth(f):
    sc.frame_set(f); bpy.context.view_layer.update(); M = HERO.matrix_world
    return M.translation + (M.to_3x3() @ V((0, 1, 0))).normalized() * 0.29
hm0 = hero_mouth(VOM_F); hd0 = (hero_mouth(VOM_F) - (HERO.matrix_world.translation)).normalized()
# capture schedule: bits are swallowed as the dolphin's mouth passes through the cloud (887-985)
mouth_cache = {f: mouth(f) for f in range(880, 1000)}
for i in range(NB):
    kind = i % 5
    if kind == 0: o = bpy.data.objects.new(f'Bit{i:03d}', SHR)
    elif kind == 2:
        o = fish_obj(f'Bit{i:03d}', random.uniform(0.07, 0.11), mat=bitm[0])
    else: o = bpy.data.objects.new(f'Bit{i:03d}', CRUMBS[i % 4])
    if o.name not in C_FX.objects:
        for u in list(o.users_collection): u.objects.unlink(o)
        C_FX.objects.link(o)
    o.rotation_mode = 'XYZ'
    sc_ = (random.uniform(1.1, 1.6) if kind == 0 else random.uniform(1.6, 2.6)) if kind != 2 else o.scale.x
    if kind != 2: o.scale = (sc_, sc_, sc_)
    t0 = VOM_F + random.uniform(0, 20)
    cone = (hd0 + V((random.gauss(0, 0.55), random.gauss(0, 0.55), random.gauss(0, 0.45)))).normalized()
    v0 = random.uniform(0.8, 2.2); drag = random.uniform(1.6, 2.6)
    rot_v = V((random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(-4, 4)))
    cf = int(random.uniform(892, 984))
    def bitpos(f):
        if f < t0: return hm0
        t = (f - t0) / 60.0
        travel = v0 / drag * (1 - math.exp(-drag * t))
        return hm0 + cone * travel + V((0.05 * math.sin(f / 40 + i), 0.05 * math.cos(f / 50 + i), -0.035 * t))
    P_ = None
    for f in list(range(int(t0), cf + 1, 2)) + [cf]:
        p = bitpos(f)
        if f > cf - 16:       # sucked into the dolphin's mouth
            u = (f - (cf - 16)) / 16.0; u = u * u * (3 - 2 * u); p = p.lerp(mouth_cache[min(max(f, 880), 999)], u)
        o.location = p; o.rotation_euler = rot_v * (f / 60.0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    show_ranges(o, [(int(t0) + 1, cf), (1600, 1599)] if False else [(int(t0) + 1, cf)])
    BITS.append(o)
# gill bubbles while stressed (f380-520) and the burst puff
bub_m = bpy.data.materials.new('Bubble'); bub_m.use_nodes = True; NN = bub_m.node_tree.nodes; LL = bub_m.node_tree.links
for n in list(NN):
    if n.type == 'BSDF_PRINCIPLED': NN.remove(n)
lw = NN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
trn = NN.new('ShaderNodeBsdfTransparent'); emb = NN.new('ShaderNodeEmission'); emb.inputs['Color'].default_value = (*srgb('#ffffff'), 1); emb.inputs['Strength'].default_value = 1.6
mxs = NN.new('ShaderNodeMixShader'); LL.new(lw.outputs['Facing'], mxs.inputs[0]); LL.new(trn.outputs[0], mxs.inputs[1]); LL.new(emb.outputs[0], mxs.inputs[2])
LL.new(mxs.outputs[0], NN['Material Output'].inputs[0])
bme_ = bpy.data.meshes.new('BubbleMesh'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0); bm.to_mesh(bme_); bm.free()
for p_ in bme_.polygons: p_.use_smooth = True
bme_.materials.append(bub_m)
for i in range(26):
    o = bpy.data.objects.new(f'GillBub{i:02d}', bme_); C_FX.objects.link(o); r_ = random.uniform(0.008, 0.02); o.scale = (r_, r_, r_)
    f0 = int(380 + i * 5.5)
    sc.frame_set(f0); bpy.context.view_layer.update(); M = HERO.matrix_world
    side = 1 if i % 2 else -1
    p0 = M.translation + (M.to_3x3() @ V((0.0, 0.15, side * 0.06)))
    for f in range(f0, f0 + 50, 4):
        sc.frame_set(f); bpy.context.view_layer.update(); M = HERO.matrix_world
        base = M.translation + (M.to_3x3() @ V((0.0, 0.15, side * 0.06)))
        t = (f - f0) / 60; o.location = base.lerp(p0, 0.0) + V((0, 0, 0.9 * t)) + (M.to_3x3() @ V((0, 0, side * 0.3 * t)))
        o.keyframe_insert('location', frame=f)
    show_ranges(o, [(f0, f0 + 46)])

# ================= BUBBLE WIPES (big soft bubbles sweeping past the lens at the set changes)
CAM = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); C_FX.objects.link(CAM); sc.camera = CAM
WB = []
for wi, (wa, wz) in enumerate(WIPES):
    for i in range(34):
        o = bpy.data.objects.new(f'Wipe{wi}_{i:02d}', bme_); C_FX.objects.link(o); o.parent = CAM
        r_ = random.uniform(0.05, 0.16); o.scale = (r_, r_, r_)
        x = random.uniform(-0.38, 0.38); dz = random.uniform(0.9, 1.6)
        rise = 1 if wi != 1 else 1     # bubbles always rise
        f0 = wa + random.uniform(0, 8); f1 = wz - random.uniform(0, 8)
        for f, yy in ((int(f0), -1.5), (int(f1), 1.5)):
            o.location = (x * dz, yy * dz * 0.9, -dz); o.keyframe_insert('location', frame=f)
        set_interp(o, 'LINEAR')
        show_ranges(o, [(int(f0), int(f1))])

# ================= CAMERA
exec(open(os.path.join(HERE, 'camera.py')).read())
key_camera()

# ================= RENDER SETTINGS (preview-friendly; package.py sets the farm values)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
for o in [FISH] + list(CORALS.values()): o.hide_render = True
sc['FEND'] = FEND
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
for f in (1185, 1203, 1210, 1226):
    sc.frame_set(f); bpy.context.view_layer.update()
    print('FIST', f, tuple(round(x, 2) for x in MRIG.matrix_world @ MRIG.pose.bones['mixamorig:RightHand'].head), 'tgt', tuple(round(x, 2) for x in T['R'][0].matrix_world.translation), 'infl', T['R'][2].influence)
print('BUILT', OUT)
