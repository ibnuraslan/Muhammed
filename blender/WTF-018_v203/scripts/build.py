"""WTF-018 v203 build (client rules Dec 28 + director full audit): blender -b --factory-startup --python build.py -- ASSETS_DIR RIG_BLEND REPO_BLENDER_DIR OUT.blend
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
SH = {1: (1, 84), 2: (85, 997), 3: (998, 1303), 4: (1304, 1644), 5: (1645, FEND)}
WIPES = [(72, 96), (986, 1010), (1292, 1316), (1633, 1657)]
RF = V((2000, 0, 0))

C_BOAT = coll('BOAT'); C_REEF = coll('REEF'); C_CH = coll('CHAR'); C_FX = coll('FX')

# ================= WORLD: aqua sky, no clouds (boat set)
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1)
ramp.color_ramp.elements[1].position = 0.56; ramp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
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
# (v203: no hull logo - client rule Dec 28: no 'DA KRAS FILMS' anywhere)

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
# S3 (998-1303): writes the 11 tally marks in a hand-held notebook (head down, small nods), then shows the page to the camera
for k_, f_ in enumerate(range(990, 1196, 18)):
    body(f_, STAND(6 + 4 * (k_ % 2), 19 + 4 * ((k_ + 1) % 2)), (0.0, 0.010 * (1 if k_ % 4 < 2 else -1), 0))
body(1206, STAND(-6, 6)); body(1228, STAND(-14, -2)); body(1262, STAND(-17, 0)); body(1303, STAND(-12, 2))
# S5 ending (1645-1765): reacts on the boat - head shake, laugh to camera
body(1630, STAND(-8, 2)); body(1648, STAND(-10, 3)); body(1664, STAND(-22, 4)); body(1678, STAND(6, 2)); body(1694, STAND(-18, -5))
body(1714, STAND(-4, -6)); body(1738, STAND(-15, -3)); body(1765, STAND(-11, -1))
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
for f, r in ((1, 0.5), (14, 0.6), (30, 0.57), (52, 0.6), (84, 0.58), (100, 0.58)):
    point_at(f, POINT_T, r)
for f in (1, 40, 84, 100): hang('R', f)
grip(MRIG, 1, 'L', 'point'); grip(MRIG, 1, 'R', 'relaxed')
# ---------------- the notebook (left hand, palm up under its left edge) and the pen (right hand, pinch), S3 only
def fmat(c, u, v, n):
    M = Matrix((u, v, n)).transposed().to_4x4(); M.translation = c; return M
NB_C = V((MX + 0.34, MY + 0.04, FLOOR + 1.06)); NB_N = V((-0.35, 0, 0.94)).normalized()
NB_V = (V((1, 0, 0)) - NB_N * NB_N.x).normalized(); NB_U = NB_V.cross(NB_N)          # U = his right (-Y), V = away from him
NB_M = fmat(NB_C, NB_U, NB_V, NB_N)
def boxmesh(name, sx, sy, z0, z1):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * sx, v.co.y * sy, z0 + (v.co.z + 0.5) * (z1 - z0)))
    bevel = bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.002, segments=2, affect='EDGES')
    bm.to_mesh(me); bm.free(); return me
NB = bpy.data.objects.new('Notebook', boxmesh('NotebookCover', 0.16, 0.22, -0.016, -0.004)); C_BOAT.objects.link(NB)
NB.data.materials.append(mat_basic('NotebookCover', '#1f4f8a', rough=0.55))
PAGE = bpy.data.objects.new('NotebookPage', boxmesh('NotebookPage', 0.148, 0.208, -0.006, 0.0)); C_BOAT.objects.link(PAGE)
PAGE.data.materials.append(mat_basic('Paper', '#fbf7ea', rough=0.8))
NB.matrix_world = NB_M; PAGE.matrix_world = NB_M; PAGE.parent = NB; PAGE.matrix_parent_inverse = NB_M.inverted()
def page_pt(u, v, h=0.0): return NB_C + NB_U * u + NB_V * v + NB_N * h
# left hand: wrist outside the left edge, palm up, fingers under the book toward its right side
F_L = (NB_V * 0.95 + NB_U * 0.05).normalized()          # tray hold: fingers under the book pointing away, thumb outside the left edge
WL = NB_C - NB_V * 0.15 - NB_U * 0.045 - NB_N * 0.036
def hold_left(f, wrist=None, M3=None):
    bpy.context.scene.frame_set(f); sh = shoulder('L')
    key_ik_m(T, 'L', f, wrist if wrist is not None else WL, M3 if M3 is not None else mperf.hand_rot('L', F_L, NB_N), sh + V((-0.15, 0.40, -0.45)))
for f in (990, 1100, 1206):
    hold_left(f)
grip(MRIG, 990, 'L', 'flat')
bpy.context.scene.frame_set(1100); bpy.context.view_layer.update()
HW_L = MRIG.matrix_world @ MRIG.pose.bones['mixamorig:LeftHand'].matrix
cn = NB.constraints.new('CHILD_OF'); cn.target = MRIG; cn.subtarget = 'mixamorig:LeftHand'; cn.inverse_matrix = HW_L.inverted()
REL_L = HW_L.inverted() @ NB_M                      # notebook in left-hand space
# right hand: palm toward the page, fingers forward-left, pen tip 14 cm along the fingers + 5.5 cm below the palm
F_R = (NB_V * 0.8 - NB_U * 0.25).normalized(); N_R = -NB_N
M_R = mperf.hand_rot('R', F_R, N_R)
def tip_to_wrist(tp): return tp - F_R * 0.14 - N_R * 0.055
def write_key(f, tp):
    bpy.context.scene.frame_set(f); sh = shoulder('R')
    key_ik_m(T, 'R', f, tip_to_wrist(tp), M_R, sh + V((-0.15, -0.42, -0.40)))
TALLY_F = [1036, 1052, 1068, 1084, 1102, 1120, 1136, 1150, 1164, 1182, 1202]
STROKES = []
for g in range(2):
    u0 = -0.048 + g * 0.052
    for i in range(4): STROKES.append(((u0 + i * 0.009, 0.072), (u0 + i * 0.009 + 0.002, 0.030)))
    STROKES.append(((u0 - 0.006, 0.066), (u0 + 0.034, 0.036)))
STROKES.append(((0.060, 0.072), (0.062, 0.030)))
write_key(990, page_pt(-0.02, 0.05, 0.03)); write_key(1020, page_pt(-0.045, 0.076, 0.02))
for (a_, b_), f in zip(STROKES, TALLY_F):
    write_key(f - 9, page_pt(a_[0], a_[1], 0.016)); write_key(f - 7, page_pt(a_[0], a_[1], 0.003))
    write_key(f, page_pt(b_[0], b_[1], 0.003)); write_key(f + 3, page_pt(b_[0], b_[1], 0.016))
grip(MRIG, 990, 'R', 'pinch')
# pen: child of the right hand, placed at f1100 (tip under the curled fingers, end rising between thumb and index)
bpy.context.scene.frame_set(1100); bpy.context.view_layer.update()
HW_R = MRIG.matrix_world @ MRIG.pose.bones['mixamorig:RightHand'].matrix
wr = HW_R.translation.copy(); f_ = (HW_R.to_3x3() @ (mperf.PALM['R'][2].copy() * 0 + V((0, 1, 0)))).normalized()
f_ = F_R; n_ = N_R; t_ = f_.cross(n_).normalized()
tip = wr + f_ * 0.14 + n_ * 0.055; tail = tip - f_ * 0.07 - n_ * 0.12 + t_ * 0.02
pen_me = bpy.data.meshes.new('Pen'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0045, radius2=0.0045, depth=1.0)
for v in bm.verts: v.co.z += 0.5
bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0008, radius2=0.0045, depth=0.012, matrix=Matrix.Translation((0, 0, -0.006)))
bm.to_mesh(pen_me); bm.free()
PEN = bpy.data.objects.new('Pen', pen_me); C_BOAT.objects.link(PEN)
L_ = (tail - tip).length; PEN.matrix_world = Matrix.Translation(tip) @ (tail - tip).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, L_, 1))
PEN.data.materials.append(mat_basic('PenBody', '#203a6b', rough=0.35))
cp = PEN.constraints.new('CHILD_OF'); cp.target = MRIG; cp.subtarget = 'mixamorig:RightHand'; cp.inverse_matrix = HW_R.inverted()
# the tally marks: drawn on the page by the pen tip (each stroke grows with the pen), parented to the notebook
tmat = mat_basic('TallyInk', '#173a73', rough=0.6); tmat_hot = mat_basic('TallyHot', '#ff6a00', rough=0.5, emit=0.6, emit_col='#ff7a1a')
for k, ((a_, b_), f) in enumerate(zip(STROKES, TALLY_F)):
    pa, pb = page_pt(a_[0], a_[1], 0.0007), page_pt(b_[0], b_[1], 0.0007); d_ = pb - pa
    me = bpy.data.meshes.new(f'Tally{k}'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co.y += 0.5
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f'Tally{k}', me); C_BOAT.objects.link(o)
    yv = d_.normalized(); xv = yv.cross(NB_N).normalized()
    o.matrix_world = fmat(pa, xv, yv, NB_N) @ Matrix.Diagonal((0.0042, d_.length, 0.0012, 1))
    o.data.materials.append(tmat_hot if k == 10 else tmat)
    o.parent = NB; o.matrix_parent_inverse = NB_M.inverted()
    sc0 = o.scale.copy(); o.scale = (sc0.x, 0.001, sc0.z); o.keyframe_insert('scale', frame=f - 7)
    o.scale = sc0; o.keyframe_insert('scale', frame=f)
    show_ranges(o, [(f - 7, 1303)])
# f1206-1262: the right hand drops to the side (pen kept), the left hand lifts the notebook to show the 11 marks to the camera
for f in (1210, 1262, 1303): hang('R', f, 0.06)
SHOW_C = V((MX + 0.42, MY - 0.06, FLOOR + 1.24)); CAM_SHOW = V((MX + 1.35, MY - 0.25, FLOOR + 1.5))
sn = (CAM_SHOW - SHOW_C).normalized(); sv = (V((0, 0, 1)) - sn * sn.z).normalized(); su = sv.cross(sn)
M_SHOW = fmat(SHOW_C, su, sv, sn)
HW_SHOW = M_SHOW @ REL_L.inverted()
for f in (1224, 1262, 1290):
    hold_left(f, HW_SHOW.translation.copy() + (V((0, 0, -0.03)) if f == 1290 else V()), HW_SHOW.to_3x3().normalized())
for f in (1303,): hold_left(f, HW_SHOW.translation.copy() + V((0, 0, -0.05)), HW_SHOW.to_3x3().normalized())
# ending: both arms hang (the notebook and pen are put away)
for f in (1640, 1700, 1765): hang('R', f, 0.05); hang('L', f)
grip(MRIG, 1640, 'R', 'relaxed'); grip(MRIG, 1640, 'L', 'relaxed')
for o in (NB, PAGE, PEN): show_ranges(o, [(990, 1303)])
set_interp(MRIG, 'BEZIER')
for s_ in 'LR':
    for o in T[s_][:2]: set_interp(o, 'BEZIER')
FB = [(2, 'eyeswide', 5), (26, 'disbelief', 6), (56, 'eyeswide', 8),
      (992, 'focus', 6), (1030, 'squint', 8), (1062, 'focus', 6), (1100, 'think', 8), (1140, 'focus', 6), (1176, 'eyeswide', 6),
      (1204, 'delight', 5), (1222, 'grin', 6), (1250, 'proud', 8),
      (1646, 'disbelief', 6), (1664, 'eyeswide', 6), (1680, 'laugh', 6), (1700, 'grin', 6), (1724, 'laugh', 6), (1748, 'grin', 8)]
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.6, vv * 1.5) for kk, vv in v.items()}
face_beats(MBODY, FB, FEND)
blinks(MBODY, [36, 1000, 1075, 1160, 1255, 1290, 1656, 1736])
JAW = MRIG.pose.bones['mixamorig:Jaw']; JAW.rotation_mode = 'QUATERNION'
for f, d in ((1, 0), (18, 3), (40, 1), (60, 2), (84, 1), (998, 0), (1120, 1), (1200, 1), (1222, 3), (1262, 2), (1303, 1),
             (1646, 1), (1664, 3), (1680, 6), (1692, 3), (1704, 6), (1724, 4), (1740, 6), (1765, 3)):
    JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAW.keyframe_insert('rotation_quaternion', frame=f)
for o in MC.objects:
    if o.type == 'MESH': show_ranges(o, [(1, 84), (998, 1303), (1645, FEND)])

fl_ = bpy.data.lights.new('B_Fill', 'AREA'); fl_.energy = 220; fl_.size = 2.0; fl_.color = srgb('#fff4e6')
FLO = bpy.data.objects.new('B_Fill', fl_); C_BOAT.objects.link(FLO); FLO.location = (MX + 3.0, MY - 2.0, FLOOR + 2.4)
FLO.rotation_euler = (V((MX, MY, FLOOR + 1.4)) - FLO.location).to_track_quat('-Z', 'Y').to_euler()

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
rp.color_ramp.elements[0].position = 0.12; rp.color_ramp.elements[0].color = (*srgb('#0f6f9e'), 1)
rp.color_ramp.elements[1].position = 0.37; rp.color_ramp.elements[1].color = (*srgb('#2f9fcc'), 1)
e = rp.color_ramp.elements.new(0.52); e.color = (*srgb('#8fe0f4'), 1)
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
vor = NN.new('ShaderNodeTexVoronoi'); vor.voronoi_dimensions = '4D'; vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 2.6
warp = tex_noise(NN, LL, 0.8, 2); LL.new(tcs.outputs['Object'], warp.inputs['Vector'])
wadd = NN.new('ShaderNodeVectorMath'); wadd.operation = 'MULTIPLY_ADD'; wadd.inputs[1].default_value = (0.6, 0.6, 0.6)
LL.new(warp.outputs['Color'], wadd.inputs[0]); LL.new(tcs.outputs['Object'], wadd.inputs[2]); LL.new(wadd.outputs[0], vor.inputs['Vector'])
vor.inputs['W'].default_value = 0.0; vor.inputs['W'].keyframe_insert('default_value', frame=1)
vor.inputs['W'].default_value = 1765 * 0.012; vor.inputs['W'].keyframe_insert('default_value', frame=1765)
set_interp(sm.node_tree, 'LINEAR')
cr = NN.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.16
cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0; LL.new(vor.outputs['Distance'], cr.inputs['Value'])
nz = tex_noise(NN, LL, 2.0, 4); LL.new(tcs.outputs['Object'], nz.inputs['Vector'])
mx = NN.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb('#d9b47c'), 1); mx.inputs[7].default_value = (*srgb('#efd6a4'), 1)
LL.new(nz.outputs['Fac'], mx.inputs['Factor'])
ca = NN.new('ShaderNodeMix'); ca.data_type = 'RGBA'; ca.blend_type = 'ADD'; ca.inputs[7].default_value = (*srgb('#bff8ff'), 1)
cm_ = NN.new('ShaderNodeMath'); cm_.operation = 'MULTIPLY'; cm_.inputs[1].default_value = 0.16; LL.new(cr.outputs[0], cm_.inputs[0])
LL.new(cm_.outputs[0], ca.inputs['Factor']); LL.new(mx.outputs[2], ca.inputs[6])
cdat = NN.new('ShaderNodeCameraData'); fr = NN.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 5; fr.inputs['From Max'].default_value = 26
fr.inputs['To Max'].default_value = 0.93; LL.new(cdat.outputs['View Distance'], fr.inputs['Value'])
fog = NN.new('ShaderNodeMix'); fog.data_type = 'RGBA'; fog.inputs[7].default_value = (*srgb('#2f9fcc'), 1); LL.new(fr.outputs[0], fog.inputs['Factor'])
LL.new(ca.outputs[2], fog.inputs[6]); LL.new(fog.outputs[2], P.inputs['Base Color'])
P.inputs['Roughness'].default_value = 0.8
bmp = NN.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.3; nz2 = NN.new('ShaderNodeTexWave'); nz2.inputs['Scale'].default_value = 1.6; nz2.inputs['Distortion'].default_value = 6.0; nz2.inputs['Detail'].default_value = 3.0
LL.new(tcs.outputs['Object'], nz2.inputs['Vector'])
LL.new(nz2.outputs['Fac'], bmp.inputs['Height']); LL.new(bmp.outputs['Normal'], P.inputs['Normal'])
FLOORO.data.materials.append(sm)
# surface seen from below (bright rippling ceiling), and the boat hull above (S4 ending)
sfm = bpy.data.meshes.new('SurfaceBelow'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=160); bm.to_mesh(sfm); bm.free()
SURF = bpy.data.objects.new('SurfaceBelow', sfm); C_REEF.objects.link(SURF); SURF.location = RF + V((0, 0, 13)); SURF.visible_shadow = False
um = bpy.data.materials.new('SurfaceBelow'); um.use_nodes = True; NN = um.node_tree.nodes; LL = um.node_tree.links
for n in list(NN):
    if n.type == 'BSDF_PRINCIPLED': NN.remove(n)
tcu = NN.new('ShaderNodeTexCoord'); vu = NN.new('ShaderNodeTexVoronoi'); vu.voronoi_dimensions = '4D'; vu.feature = 'DISTANCE_TO_EDGE'; vu.inputs['Scale'].default_value = 0.16
LL.new(tcu.outputs['Object'], vu.inputs['Vector'])
vu.inputs['W'].default_value = 0; vu.inputs['W'].keyframe_insert('default_value', frame=1); vu.inputs['W'].default_value = 18; vu.inputs['W'].keyframe_insert('default_value', frame=1765)
set_interp(um.node_tree, 'LINEAR')
ur = NN.new('ShaderNodeValToRGB'); ur.color_ramp.elements[0].position = 0.0; ur.color_ramp.elements[0].color = (*srgb('#c2f2fb'), 1)
ur.color_ramp.elements[1].position = 0.012; ur.color_ramp.elements[1].color = (*srgb('#a4ecfa'), 1); LL.new(vu.outputs['Distance'], ur.inputs[0])
eu = NN.new('ShaderNodeEmission'); eu.inputs['Strength'].default_value = 1.3; LL.new(ur.outputs[0], eu.inputs['Color']); LL.new(eu.outputs[0], NN['Material Output'].inputs[0])
SURF.data.materials.append(um)
# reef dressing: rock arch + scattered corals (recoloured, saturated)
rroot, _ = import_glb(f'{AS}/rock.glb', C_REEF, 'RockImp', 5.5)
ROCK = bake_root(rroot, C_REEF, 'RockArch'); ROCK.location = RF + V((8.0, -8.0, 0.9)); ROCK.rotation_euler.z = 0.4
rk = coral_mat('rock', '#7d766f') if False else None

CORALS = {}
for n, sz in (('coral_red', 1.1), ('coral_red2', 0.9), ('coral_brain', 0.8)):
    r0, _ = import_glb(f'{AS}/{n}.glb', C_REEF, n + 'Imp', sz)
    o = bake_root(r0, C_REEF, 'SRC_' + n); o.location = RF + V((0, 0, -50)); CORALS[n] = o
    o.hide_render = True; o.hide_viewport = True
COLS = ['#e07a5f', '#c85c7a', '#f2a65a', '#8e6bb8', '#e8c46a', '#b5523b', '#6aa89a']
def coral_mat(i, c):
    m_ = mat_basic(f'Coral_{i}', c, rough=0.6); N_ = m_.node_tree.nodes; L_ = m_.node_tree.links; P_ = N_['Principled BSDF']
    tc_ = N_.new('ShaderNodeTexCoord'); nz_ = N_.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 7.0; nz_.inputs['Detail'].default_value = 4.0
    L_.new(tc_.outputs['Object'], nz_.inputs['Vector'])
    mx_ = N_.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.inputs[6].default_value = (*srgb(c), 1)
    r_, g_, b_ = srgb(c); mx_.inputs[7].default_value = (r_ * 0.45, g_ * 0.42, b_ * 0.5, 1); L_.new(nz_.outputs['Fac'], mx_.inputs['Factor'])
    L_.new(mx_.outputs[2], P_.inputs['Base Color'])
    bp_ = N_.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.35; L_.new(nz_.outputs['Fac'], bp_.inputs['Height']); L_.new(bp_.outputs['Normal'], P_.inputs['Normal'])
    return m_
cmat = [coral_mat(i, c) for i, c in enumerate(COLS)]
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
rk = coral_mat('Rock', '#7d766f'); rk.name = 'Rock'
ROCK.data.materials.clear(); ROCK.data.materials.append(rk)
for i in range(26):
    px, py = (-6 + 18 * i / 26, -4 + 26 * i / 26)
    x = px + random.choice((-1, 1)) * random.uniform(3.0, 6.5); y = py + random.uniform(-1.5, 1.5)
    o = bpy.data.objects.new(f'Rock{i:02d}', ROCK.data); C_REEF.objects.link(o)
    s_ = random.uniform(0.12, 0.3); o.scale = (s_, s_, s_ * random.uniform(0.6, 1.0)); o.rotation_euler = (0, 0, random.uniform(0, 6.28))
    g = ray_down(RF.x + x, RF.y + y, 8.0); o.location = (RF.x + x, RF.y + y, (g.z if g else RF.z) - 0.25)
# seagrass tufts (curved blades)
gm = mat_basic('Seagrass', '#3c9e4c', rough=0.5)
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
HP = hmat.node_tree.nodes['Principled BSDF']; HP.inputs['Emission Color'].default_value = (*srgb('#ffb52e'), 1)
_N = hmat.node_tree.nodes; _L = hmat.node_tree.links
_lw = _N.new('ShaderNodeLayerWeight'); _lw.inputs['Blend'].default_value = 0.25
_pw = _N.new('ShaderNodeMath'); _pw.operation = 'POWER'; _pw.inputs[1].default_value = 3.5; _L.new(_lw.outputs['Facing'], _pw.inputs[0])
GLOW = _N.new('ShaderNodeValue'); GLOW.name = 'GlowAmount'
_mu = _N.new('ShaderNodeMath'); _mu.operation = 'MULTIPLY'; _L.new(_pw.outputs[0], _mu.inputs[0]); _L.new(GLOW.outputs[0], _mu.inputs[1])
_L.new(_mu.outputs[0], HP.inputs['Emission Strength'])
def hero_glow(f, v):
    GLOW.outputs[0].default_value = v; GLOW.outputs[0].keyframe_insert('default_value', frame=f)
# rim glow only while the VO names it ("one", "stressed", "meal"), 0.3 s fades
for f, v in ((1, 0), (172, 0), (190, 7), (206, 7), (224, 0), (450, 0), (468, 7), (498, 7), (516, 0), (1584, 0), (1602, 7), (1628, 7), (1644, 0)):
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
# ---- HERO fish first (the dolphin follows its trail): singled out f179, zig-zag dart f222-365, panic darting f366-520, burst f524
HK = [(85, R(0.4, 0.9, 3.2)), (140, R(0.2, 1.1, 3.1)), (179, R(0.5, 1.4, 3.0)), (200, R(1.3, 2.1, 2.9)),
      (222, R(1.6, 2.6, 2.8)), (246, R(3.0, 4.4, 2.6)), (268, R(1.6, 6.2, 2.5)), (290, R(3.2, 8.0, 2.7)), (312, R(1.8, 9.8, 2.6)),
      (336, R(3.4, 11.6, 2.8)), (365, R(2.4, 13.4, 2.9)),
      (380, R(2.9, 14.2, 3.0)), (392, R(2.3, 14.7, 3.2)), (404, R(3.0, 15.3, 2.9)), (416, R(2.5, 15.8, 3.3)), (428, R(3.2, 16.2, 3.0)),
      (440, R(2.7, 16.7, 3.2)), (452, R(3.3, 17.0, 2.9)), (464, R(2.8, 17.4, 3.1)), (476, R(3.1, 17.7, 3.0)), (490, R(2.9, 18.0, 3.05)),
      (505, R(3.0, 18.25, 3.05)), (524, R(3.05, 18.4, 3.05)),
      (560, R(3.1, 18.7, 3.1)), (640, R(3.3, 19.2, 3.2)), (680, R(4.0, 19.8, 3.4)), (720, R(6.2, 21.4, 3.8)), (760, R(9.4, 23.6, 4.3))]
def hero_look(f):
    if 524 <= f <= 640: return V((0.3, 1, 0.05))     # recoils and hangs, mouth toward the cloud
    return None
hpos = bake_path(HERO, HK, 85, 760, head='Y', up='X', look=hero_look)
HK4 = [(1466, R(-0.9, 0.2, 3.0)), (1520, R(1.0, 0.8, 3.1)), (1580, R(2.6, 1.3, 3.3)), (1640, R(4.0, 1.9, 3.4)), (1720, R(5.6, 2.6, 3.5)), (1780, R(6.6, 3.0, 3.6))]
hp4f = bake_path(HERO, HK4, 1466, 1780, head='Y', up='X')
HERO.keyframe_insert('location', frame=761); HERO.keyframe_insert('location', frame=1465)
show_ranges(HERO, [(85, 760), (1466, 1644)])
def _hmouth(f):
    sc.frame_set(f); bpy.context.view_layer.update(); M = HERO.matrix_world
    return M.translation + (M.to_3x3() @ V((0, 1, 0))).normalized() * 0.29, M.translation.copy()
_m, _c = _hmouth(524); CL = _m + (_m - _c).normalized() * 1.0          # the food cloud centre
HD = hpos(505) - hpos(380); HD.z = 0; HD = HD.normalized(); SD = V((HD.y, -HD.x, 0))
# ---- DOLPHIN (S2): into the school, then ON the fish's tail along its own trail (0.37 s behind), herding it alongside while it panics,
# brakes after the burst close to the cloud, turns INTO the cloud, glides through it swallowing
DK2 = [(60, R(-9, -2.0, 5.0)), (100, R(-6.0, -1.2, 4.2)), (140, R(-3.8, -0.4, 3.6)), (168, R(-2.4, 0.2, 3.3)), (195, R(-1.0, 0.7, 3.1))]
for f in range(222, 361, 6): DK2.append((f, hpos(f - 18)))
for f, a_, b_ in ((380, -2.2, 0.2), (400, -1.7, 1.3), (425, -0.9, 1.9), (455, -0.3, 2.0), (485, -1.2, 1.6), (510, -2.0, 0.7)):
    DK2.append((f, hpos(f) + HD * a_ + SD * b_ + V((0, 0, 0.1))))
F524 = hpos(524)
DK2 += [(524, F524 - HD * 2.1 + SD * 0.3), (560, F524 - HD * 2.3 + SD * 0.4), (640, F524 - HD * 2.4 + SD * 0.7),
        (700, CL - HD * 3.0 + SD * 0.5), (760, CL - HD * 2.4 + SD * 0.3), (830, CL - HD * 2.15 + SD * 0.15), (887, CL - HD * 1.6),
        (930, CL - HD * 0.4), (970, CL + HD * 0.8), (1010, CL + HD * 2.0)]
_fs = [k[0] for k in DK2]; _fx = [pchip(_fs, [k[1][i] for k in DK2]) for i in range(3)]
dp2 = lambda f: V([g(f) for g in _fx])
def dol_look(f):
    vel = dp2(f + 2) - dp2(f - 2)
    if 340 <= f <= 523:          # herding: body angled at the panicking fish (faces it whenever it slows: no flips)
        to = (hpos(f) - dp2(f)).normalized(); return to * 0.8 + (vel.normalized() * 0.4 if vel.length > 0.05 else V())
    if 524 <= f <= 886:          # brakes, then turns into the cloud
        t = min(1.0, max(0.0, (f - 560) / 140)); to = (CL - dp2(f)).normalized()
        v_ = vel.normalized() if vel.length > 0.02 else to
        return v_.lerp(to, t)
    return None
dpos2 = bake_path(DOL, DK2, 60, 1010, head='-Y', look=dol_look)
# ---- DOLPHIN (S4): lunges at the small fish, swings back and CIRCLES the full-bellied trevally on its far side (keeps moving)
DK4 = [(1290, R(-9, -6, 4.2)), (1320, R(-6.5, -4.6, 3.8)), (1350, R(-4.0, -4.2, 3.0)), (1380, R(-2.2, -2.2, 3.6)), (1410, R(-0.2, -2.8, 3.1)),
       (1440, R(1.4, -1.2, 3.5)), (1470, R(0.9, 0.4, 3.5)), (1500, R(-0.4, 1.6, 3.4))]
# swings round behind the full-bellied trevally, swims up its far side and crosses ahead of it (always moving forward, eyeing its meal)
for f, ox, oy, oz in ((1530, -1.6, 1.4, 0.3), (1570, 0.0, 1.6, 0.45), (1610, 1.8, 1.0, 0.3), (1650, 2.8, -0.3, 0.2), (1690, 3.6, -1.2, 0.2)):
    DK4.append((f, hp4f(f) + V((ox, oy, oz))))
dpos4 = bake_path(DOL, DK4, 1290, 1700, head='-Y')
DOL.keyframe_insert('location', frame=1011); DOL.keyframe_insert('location', frame=1289)
set_interp(DOL, 'LINEAR')
def mouth(f):
    sc.frame_set(f); bpy.context.view_layer.update(); M = DOL.matrix_world
    return M.translation + (M.to_3x3() @ V((0, -1, 0))).normalized() * DLEN * 0.46
for o in [DOL] + list(DOL.children_recursive):
    if o.type == 'MESH': show_ranges(o, [(85, 997), (1304, 1644)])
# belly swell (stress, f470-520) then deflate after the burst; full belly in S4.  Fish local: up = X -> belly = -X; scale X/Z
s0 = HERO.scale.copy()
def hscale(f, bx, bz=None):
    HERO.scale = (s0.x * bx, s0.y, s0.z * (bz if bz else bx)); HERO.keyframe_insert('scale', frame=f)
for f, b in ((85, 1.0), (468, 1.0), (490, 1.12), (505, 1.2), (518, 1.28), (524, 1.05), (532, 1.0), (1455, 1.0), (1466, 1.3), (FEND, 1.3)):
    hscale(f, b, 1.0 + (b - 1) * 1.4)
# trembling (stressed): small fast roll jitter 440-520 on a child-free approach: offset keys on the wave amplitude + speed
for f, a, sp in ((85, 0.06, 0.016), (222, 0.08, 0.045), (366, 0.10, 0.05), (420, 0.13, 0.065), (470, 0.15, 0.07), (520, 0.14, 0.07), (560, 0.05, 0.012), (680, 0.08, 0.04), (760, 0.06, 0.03),
                 (1490, 0.05, 0.012)):
    hw.height = a * 0.55; hw.speed = sp; hw.keyframe_insert('height', frame=f); hw.keyframe_insert('speed', frame=f)
# SCHOOL: 110 trevallies milling, parting around the dolphin (S2 85-330), and a NEW school for the loop ending (S4 1560-1765)
SCH = []
def school_center(f):
    if f < 1000: return R(0.6 + 0.004 * (f - 85), 0.6, 3.2 + 0.4 * math.sin(f / 90))
    return R(6.0 + 0.006 * (f - 1560), 9.5, 4.4 + 0.3 * math.sin(f / 80))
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
    show_ranges(o, [(85, 340), (1550, 1644)])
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
for i in range(44):
    o = bpy.data.objects.new(f'GillBub{i:02d}', bme_); C_FX.objects.link(o); r_ = random.uniform(0.008, 0.02); o.scale = (r_, r_, r_)
    f0 = int(372 + i * 3.4)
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
