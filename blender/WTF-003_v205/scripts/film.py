"""WTF-003 v201 "The Clamp Was Inside Him for 18 Years": the film.
blender -b base.blend --python film.py -- SCRATCH OUT.blend [--stills]
base.blend = prep.py output (SUR-001 v201 sets + cast). SCRATCH holds assets/ (GLB), ph/ (Poly Haven), tex/ (monitor PNGs).
Plan: blender/director/plans/WTF-003_PLAN.md (simplified, deviations in STATUS.md). VO = 30.67 s, frames 1-1860 @ 60 fps."""
import bpy, bmesh, sys, os, math, random, glob
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *

A = sys.argv[sys.argv.index('--') + 1:]
SCR, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
FEND = 1860
V = Vector; OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60; sc['FEND'] = FEND
TOP = sc['TOP']; WARD = V(sc['WARD']); SC0 = V(sc['SC0'])
KIT = V((-20.0, 0.0, 0.0))
C_PR = coll('PROPS'); C_DEV = coll('DEVICES'); C_K = coll('SET_K'); C_S = coll('SET_S')
rnd = random.Random(3)

# ------------------------------------------------------------------ timeline (VO word starts -> frames)
# S1 1-215 stitch | S2 216-277 slot | S3 278-467 slice (clamp) | S4 468-575 ward recovered | S5 576-648 kitchen mug
# S6 649-828 pat belly -> slice (crack) | S7 829-970 kitchen pain (age 54) | S8 971-1056 scanner | S9 1057-1313 monitor -> slice break
# S10 1314-1476 surgery 3 h + dish | S11 1477-1860 ward at 54 -> 1998 OR loop
WH = {'cr1': 140, 'cr2': 206, 's3': 236, 'ins': 358, 's4': 464, 's5': 572, 's6s': 716, 's7': 824, 's8': 967, 's9': 1055, 's9s': 1146, 's10': 1308, 's11': 1473, 's11b': 1662}
WL = 2          # whip half-length (film frames): a whip is 4 film frames = 2 preview frames (director rule)

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def yawM(deg): return Matrix.Rotation(math.radians(deg), 3, 'Z')
def const_interp(idb):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def vis(o, ranges):
    show_ranges(o, ranges, FEND)
    for ch in o.children_recursive:
        if ch.type in ('MESH', 'CURVE', 'LIGHT', 'EMPTY'): show_ranges(ch, ranges, FEND)

# ================================================================== cast handles (from the SUR base)
MR, MRIG, MBODY = OB['MAIN_ROOT'], OB['Main_Rig'], OB['Main_Body']
OR_, ORIG, OBODY = OB['OLDER_ROOT'], OB['Older_Rig'], OB['Older_Body']
SR, SRIG, SBODY = OB['SECOND_ROOT'], OB['Second_Rig'], OB['Second_Body']
def ikset(rig, tag):
    T = {}
    for s, S_ in (('R', 'Right'), ('L', 'Left')):
        fa = rig.pose.bones[P + S_ + 'ForeArm']; hb = rig.pose.bones[P + S_ + 'Hand']
        T[s] = (OB[f'{tag}_IKT_{s}'], OB[f'{tag}_IKP_{s}'], fa.constraints['IK'], hb.constraints['HandRot'])
    return T
IKM = ikset(MRIG, 'M'); IKO = ikset(ORIG, 'O'); IKS = ikset(SRIG, 'S')
for rig in (MRIG, ORIG, SRIG):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
for T in (IKM, IKO, IKS):
    for s in ('R', 'L'):
        T[s][2].influence = 0.0; T[s][3].influence = 0.0
for kb in list(MBODY.data.shape_keys.key_blocks) + list(OBODY.data.shape_keys.key_blocks) + list(SBODY.data.shape_keys.key_blocks):
    if kb.name != 'Basis': kb.value = 0.0
for r_ in (MR, OR_, SR):
    r_.rotation_mode = 'XYZ'
vl.update()

# ---- wardrobe: MAIN's tee colour (mustard at home, pale-blue gown in hospital), AGE greys hair + moustache
SW = bpy.data.materials['Main_Shirt'].node_tree.nodes['ShirtSwap']
MUSTARD = SW.inputs['Shirt Colour'].default_value[:]
GOWN = (*srgb('#BFD9EE'), 1.0)
_smt = bpy.data.materials['Main_Shirt'].node_tree; _pb = _smt.nodes['Principled BSDF']
GWF = _smt.nodes.new('ShaderNodeValue'); GWF.name = 'GOWNF'; GWF.outputs[0].default_value = 0.0
_gm = _smt.nodes.new('ShaderNodeMix'); _gm.data_type = 'RGBA'; _smt.links.new(GWF.outputs[0], _gm.inputs['Factor'])
_smt.links.new(SW.outputs['Colour'], _gm.inputs[6]); _gm.inputs[7].default_value = (*srgb('#BFD9EE'), 1.0)
_smt.links.new(_gm.outputs[2], _pb.inputs['Base Color'])
def shirt(f, col):
    GWF.outputs[0].default_value = 1.0 if col is GOWN else 0.0; GWF.outputs[0].keyframe_insert('default_value', frame=f)
hm = bpy.data.materials['Main_Hair']; N_ = hm.node_tree.nodes; L_ = hm.node_tree.links; PB = N_['Principled BSDF']
src = PB.inputs['Base Color'].links[0].from_socket
age = N_.new('ShaderNodeValue'); age.name = 'AGE'; age.outputs[0].default_value = 0.0
hs_ = N_.new('ShaderNodeHueSaturation'); hs_.inputs['Saturation'].default_value = 0.08; hs_.inputs['Value'].default_value = 2.6
L_.new(src, hs_.inputs['Color'])
nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 220.0
mr_ = N_.new('ShaderNodeMapRange'); L_.new(nz.outputs['Fac'], mr_.inputs['Value']); mr_.inputs['From Min'].default_value = 0.4; mr_.inputs['From Max'].default_value = 0.6
mr_.inputs['To Min'].default_value = 0.45; mr_.inputs['To Max'].default_value = 0.8
mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L_.new(mr_.outputs[0], mu.inputs[0]); L_.new(age.outputs[0], mu.inputs[1])
mxh = N_.new('ShaderNodeMix'); mxh.data_type = 'RGBA'; L_.new(mu.outputs[0], mxh.inputs['Factor'])
dk_ = N_.new('ShaderNodeMix'); dk_.data_type = 'RGBA'; dk_.blend_type = 'MIX'; dk_.inputs['Factor'].default_value = 0.08
dk_.inputs[6].default_value = (*srgb('#120D0B'), 1); L_.new(src, dk_.inputs[7])      # near-black brown, a little texture detail on top
for lk in list(PB.inputs['Roughness'].links): L_.remove(lk)
PB.inputs['Roughness'].default_value = 0.55
PB.inputs['Sheen Weight'].default_value = 0.0; PB.inputs['Sheen Tint'].default_value = (*srgb('#5A4032'), 1)   # white sheen read as silver hair                       # client (Dec 28): MAIN's hair must read DARK, near-black
for lk in list(PB.inputs['Metallic'].links): L_.remove(lk)
PB.inputs['Metallic'].default_value = 0.0; PB.inputs['Specular IOR Level'].default_value = 0.30   # the rm map read as grey metal
L_.new(dk_.outputs[2], mxh.inputs[6]); L_.new(hs_.outputs['Color'], mxh.inputs[7]); L_.new(mxh.outputs[2], PB.inputs['Base Color'])
def set_age(f, v):
    age.outputs[0].default_value = v; age.outputs[0].keyframe_insert('default_value', frame=f)

# ================================================================== section stage (sky-blue cyc at SC0): abdomen cutaway
SEC = SC0 + V((0, 0, 0.0))
def mat_p(name, hexc, rough=0.45, coat=0.25, sss=0.0):
    m = mat_basic(name, hexc, rough=rough, coat=coat)
    return m
M_SKIN = mat_p('Sec_Skin', '#F2B58F'); M_FAT = mat_p('Sec_Fat', '#F7C341', 0.5); M_MUS = mat_p('Sec_Muscle', '#D9434E', 0.4)
M_PER = mat_p('Sec_Peritoneum', '#F28FA0', 0.4); M_INT = mat_p('Sec_Intestine', '#F49A86', 0.35, 0.35); M_COL = mat_p('Sec_Colon', '#E8786E', 0.38, 0.3)
# shell: three concentric half-elliptic tubes (back half only, open towards the camera at -Y), 1.0 m tall
def half_tube(name, rx_out, ry_out, t, h, mat, z0, segs=64):
    bm = bmesh.new(); rings = []
    for (rx, ry) in ((rx_out, ry_out), (rx_out - t, ry_out - t)):
        ring = []
        for i in range(segs + 1):
            a = math.pi * i / segs                          # 0..pi : x from +rx to -rx through +y (back)
            ring.append((rx * math.cos(a), ry * math.sin(a)))
        rings.append(ring)
    vs = {}
    for k, ring in enumerate(rings):
        for j, z in enumerate((z0, z0 + h)):
            vs[(k, j)] = [bm.verts.new((SEC.x + x, SEC.y + y, SEC.z + z)) for x, y in ring]
    for i in range(segs):
        for (a, b) in (((0, 0), (0, 1)), ((1, 1), (1, 0)), ((0, 1), (1, 1)), ((1, 0), (0, 0))):
            bm.faces.new((vs[a][i], vs[a][i + 1], vs[b][i + 1], vs[b][i]))
    for j in (0, 1):                                            # cut faces at the two ends (the visible layer edges)
        for i in (0, segs):
            bm.faces.new((vs[(0, 0)][i], vs[(1, 0)][i], vs[(1, 1)][i], vs[(0, 1)][i])) if j == 0 else None
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = OB.new(name, me); C_S.objects.link(o); me.materials.append(mat)
    for p_ in me.polygons: p_.use_smooth = True
    bpy.context.view_layer.objects.active = o
    return o
H_SL = 0.9; Z_SL = 0.35
SH_SKIN = half_tube('Sec_SkinShell', 0.82, 0.60, 0.035, H_SL, M_SKIN, Z_SL)
SH_FAT = half_tube('Sec_FatShell', 0.785, 0.565, 0.075, H_SL, M_FAT, Z_SL)
SH_MUS = half_tube('Sec_MuscleShell', 0.71, 0.49, 0.07, H_SL, M_MUS, Z_SL)
SH_PER = half_tube('Sec_PeritShell', 0.64, 0.42, 0.012, H_SL, M_PER, Z_SL)
# the front lips: thin layered caps along the cut rim (top and bottom of the slice: horizontal cut faces)
def rim_cap(name, z, mat_list):
    for k, (rx, ry, t, m) in enumerate(mat_list):
        bm = bmesh.new(); segs = 64; outer = []; inner = []
        for i in range(segs + 1):
            a = math.pi * i / segs
            outer.append(bm.verts.new((SEC.x + rx * math.cos(a), SEC.y + ry * math.sin(a), SEC.z + z)))
            inner.append(bm.verts.new((SEC.x + (rx - t) * math.cos(a), SEC.y + (ry - t) * math.sin(a), SEC.z + z)))
        for i in range(segs): bm.faces.new((outer[i], outer[i + 1], inner[i + 1], inner[i]))
        me = bpy.data.meshes.new(f'{name}{k}'); bm.to_mesh(me); bm.free(); o = OB.new(f'{name}{k}', me); C_S.objects.link(o); me.materials.append(m)
LAY = [(0.82, 0.60, 0.035, M_SKIN), (0.785, 0.565, 0.075, M_FAT), (0.71, 0.49, 0.07, M_MUS), (0.64, 0.42, 0.012, M_PER)]
rim_cap('Sec_TopCap', Z_SL + H_SL, LAY); rim_cap('Sec_BotCap', Z_SL, LAY)
# muscle fibre stripes on the muscle cut faces: wave texture bump (clean, low strength)
mt = M_MUS.node_tree; wv = mt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40; bp = mt.nodes.new('ShaderNodeBump')
bp.inputs['Strength'].default_value = 0.25; mt.links.new(wv.outputs['Fac'], bp.inputs['Height']); mt.links.new(bp.outputs['Normal'], mt.nodes['Principled BSDF'].inputs['Normal'])
ft = M_FAT.node_tree; vz = ft.nodes.new('ShaderNodeTexVoronoi'); vz.inputs['Scale'].default_value = 28; bp2 = ft.nodes.new('ShaderNodeBump')
bp2.inputs['Strength'].default_value = 0.35; ft.links.new(vz.outputs['Distance'], bp2.inputs['Height']); ft.links.new(bp2.outputs['Normal'], ft.nodes['Principled BSDF'].inputs['Normal'])
# intestines (Sketchfab CC-BY, antonia.sundberg) inside the shell
INT_R, INT_M = import_glb(os.path.join(SCR, 'assets', 'intestine.glb'), C_S, 'Intestines', target_size=0.95, axis='max', ground=True)
INT_R.location += V((SEC.x, SEC.y + 0.06, SEC.z + Z_SL - 0.02))
for o in INT_M:
    o.data.materials.clear()
for o in INT_M:
    o.data.materials.append(M_COL if 'Tjock' in o.name else M_INT)
    for p_ in o.data.polygons: p_.use_smooth = True
    d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.45
vl.update()
pts = [o.matrix_world @ V(c) for o in INT_M for c in o.bound_box]
IMN = V([min(p[i] for p in pts) for i in range(3)]); IMX = V([max(p[i] for p in pts) for i in range(3)])
print('INTESTINE BOX', IMN, IMX)
# ---- the clamp (Sketchfab CC-BY "SURGICAL INSTRUMENT", ferofluid): pean / Kelly hemostat, the leftmost instrument of the set
def build_clamp():
    before = set(OB); bpy.ops.import_scene.gltf(filepath=os.path.join(SCR, 'assets', 'instruments.glb'))
    new = [o for o in OB if o not in before]
    ms = [o for o in new if o.type == 'MESH']
    o = ms[0]
    for e in new:
        if e.type == 'MESH':
            mw = e.matrix_world.copy(); e.parent = None; e.matrix_world = mw
    for e in new:
        if e.type != 'MESH': OB.remove(e, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    keep_jaw, keep_handle = [], []
    for f_ in bm.faces:
        c = f_.calc_center_median()
        if c.x < -0.150 and c.x > -0.242:
            (keep_jaw if c.z > 0.026 else keep_handle).append(f_.index)
    parts = []
    for nm, idx in (('Clamp_Jaws', set(keep_jaw)), ('Clamp_Handles', set(keep_handle))):
        b2 = bm.copy(); b2.faces.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[f_ for f_ in b2.faces if f_.index not in idx], context='FACES')
        bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context='VERTS')
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces[:])
        me = bpy.data.meshes.new(nm); b2.to_mesh(me); b2.free(); parts.append(me)
    bm.free(); OB.remove(o, do_unlink=True)
    # common frame: origin at the box lock (x=-0.196, z=0.026), length along +Y (jaws +Y), 1 unit = 1 m (0.227 m long)
    piv = V((-0.196, 0.0, 0.026))
    Rm = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_4x4()     # model z -> +Y, model y -> -Z (flat on the table)
    out = []
    for me in parts:
        me.transform(Matrix.Translation(-piv)); me.transform(Rm)
        out.append(me)
    return out
CLAMP_JAW_ME, CLAMP_HAN_ME = build_clamp()
M_STEEL = mat_basic('Clamp_Steel', '#EEF2F7', rough=0.32, metal=1.0)
M_STEEL_OLD = mat_basic('Clamp_SteelOld', '#A99A82', rough=0.42, metal=0.85)       # 18 years later: tarnished
for me in (CLAMP_JAW_ME, CLAMP_HAN_ME):
    me.materials.append(M_STEEL)
def clamp_obj(name, coll_, scale, mat=None):
    root = OB.new(name, None); coll_.objects.link(root); root.empty_display_size = 0.05
    objs = []
    for me, nm in ((CLAMP_JAW_ME, 'J'), (CLAMP_HAN_ME, 'H')):
        o = OB.new(f'{name}_{nm}', me); coll_.objects.link(o); o.parent = root
        sol = o.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.0025; sol.offset = 0.0
        bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = 0.0006; bv.segments = 2
        o.modifiers.new('Sub', 'SUBSURF').levels = 1
        if mat: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
        objs.append(o)
    root.scale = (scale, scale, scale)
    return root, objs
# slice clamp: scaled 4.2x (a 0.95 m intestine block ~ 25 cm real -> x3.8; read-scale 4.2), lying beside the coils on the right
CS = 2.6
SCL, SCL_O = clamp_obj('SecClamp', C_S, CS)
SCL_POS = V((SEC.x + 0.40, SEC.y + 0.02, SEC.z + Z_SL + 0.30))
SCL.location = SCL_POS; SCL.rotation_euler = (math.radians(78), math.radians(0), math.radians(-24))
# second state set: tarnished pieces (crack/broken), same pose; jaws piece drifts apart at the break
SCB, SCB_O = clamp_obj('SecClampOld', C_S, CS, M_STEEL_OLD)
SCB.location = SCL_POS; SCB.rotation_euler = SCL.rotation_euler.copy()
SCB_J, SCB_H = SCB_O
# hairline crack device on the old clamp (thin dark line at the lock) and the break (S9 f1200: jaws ease 2.5 cm apart + tilt)
crack = mat_basic('Clamp_Crack', '#1A1410', rough=0.6)
bpy.ops.mesh.primitive_cube_add(size=1); CRK = bpy.context.active_object; CRK.name = 'Dev_Crack'; link_to(CRK, C_S)
CRK.scale = (0.009, 0.0009, 0.004); CRK.parent = SCB; CRK.location = (0.0005, 0.0, 0.0); CRK.data.materials.append(crack)
SCB_J.location = (0, 0, 0); SCB_J.rotation_euler = (0, 0, 0)
for f_, loc, rz in ((1, (0, 0, 0), 0), (1196, (0, 0, 0), 0), (1214, (0.004, 0.009, 0.0), 6), (1300, (0.0045, 0.010, 0.0), 7)):
    SCB_J.location = loc; SCB_J.rotation_euler = (0, 0, math.radians(rz)); SCB_J.keyframe_insert('location', frame=f_); SCB_J.keyframe_insert('rotation_euler', frame=f_)
# stage lights: the cyc's own key/fill/rim are kept; aim them at the slice
for ln in ('SC_Key', 'SC_Fill', 'SC_Rim'):
    l_ = OB.get(ln)
    if l_: l_.rotation_euler = (V((SEC.x, SEC.y + 0.1, SEC.z + 0.8)) - l_.location).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== kitchen (Set K, at KIT): island counter, back counter, window
def ph_append(asset, names=None):
    fs = glob.glob(os.path.join(SCR, 'ph', asset, '*.blend'))
    with bpy.data.libraries.load(fs[0], link=False) as (src_, dst):
        dst.objects = [n for n in src_.objects if (names is None or n in names)]
    objs = [o for o in dst.objects if o is not None]
    for o in objs: C_K.objects.link(o)
    return objs
def ph_group(asset, loc, yaw=0.0, scale=1.0, names=None, coll_=C_K):
    objs = ph_append(asset, names)
    root = OB.new(asset + '_root', None); coll_.objects.link(root)
    for o in objs:
        if o.parent is None or o.parent not in objs: o.parent = root
        if coll_ is not C_K: link_to(o, coll_)
    root.location = loc; root.rotation_euler = (0, 0, math.radians(yaw)); root.scale = (scale,) * 3
    return root, objs
M_WALL = mat_basic('K_Wall', '#2FA7A0', rough=0.6)            # saturated teal
M_WALL2 = mat_basic('K_WallSide', '#F2A33A', rough=0.6)       # warm mustard-orange side wall
M_CAB = mat_basic('K_Cabinet', '#F4F1EA', rough=0.35)
M_TOP = mat_basic('K_Worktop', '#5A3B2A', rough=0.3, coat=0.3)
M_HAND = mat_basic('K_Handle', '#C9CED6', rough=0.25, metal=1.0)
M_SKY = emit_mat('K_Sky', '#7FD3FF', 3.0)
FL = pbr('K_Floor', os.path.join(SCR, 'ph', 'wood_floor_deck'), scale=2.0, bump=0.3)
def box(name, size, loc, mat, coll_=C_K, bev=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True); link_to(o, coll_); o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 3)
    return o
box('K_Floor', (6, 6, 0.02), KIT + V((0, 0, -0.01)), FL, bev=0)
box('K_BackWall', (6, 0.1, 3.0), KIT + V((0, 1.30, 1.5)), M_WALL, bev=0)
box('K_SideWallL', (0.1, 6, 3.0), KIT + V((-2.4, 0, 1.5)), M_WALL2, bev=0)
box('K_SideWallR', (0.1, 6, 3.0), KIT + V((2.4, 0, 1.5)), M_WALL2, bev=0)
box('K_Ceiling', (6, 6, 0.05), KIT + V((0, 0, 2.9)), M_CAB, bev=0)
# window in the back wall (frame + sky plane behind), upper right of MAIN
WX, WZ = 0.95, 1.65
for nm, sz, off in (('K_WinFrameT', (1.1, 0.12, 0.06), (0, 0, 0.53)), ('K_WinFrameB', (1.16, 0.2, 0.07), (0, -0.04, -0.53)),
                    ('K_WinFrameL', (0.06, 0.12, 1.06), (-0.53, 0, 0)), ('K_WinFrameR', (0.06, 0.12, 1.06), (0.53, 0, 0)),
                    ('K_WinMullion', (0.035, 0.08, 1.0), (0, 0, 0))):
    box(nm, sz, KIT + V((WX, 1.24, WZ)) + V(off), M_CAB, bev=0.008)
sk_ = box('K_WinSky', (1.0, 0.02, 1.0), KIT + V((WX, 1.27, WZ)), M_SKY, bev=0)
# the wall behind the window is cut by a hole: boolean on the back wall
bw = OB['K_BackWall']; hole = box('K_WinHole', (1.02, 0.4, 1.02), KIT + V((WX, 1.30, WZ)), M_CAB, bev=0)
bo = bw.modifiers.new('Hole', 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'; hole.hide_render = True; hole.hide_viewport = True
sk_.location.y = KIT.y + 1.40
# back counter (base cabinets + worktop) along the back wall, the stove in it, kettle + bowl + plant on it
BCY = 1.25 - 0.32
box('K_BackCab', (3.6, 0.6, 0.86), KIT + V((-0.6, BCY, 0.43)), M_CAB)
for i in range(6):
    x = KIT.x - 2.2 + i * 0.6 + 0.3
    box(f'K_BackDoor{i}', (0.56, 0.02, 0.70), V((x, KIT.y + BCY - 0.305, 0.44)), M_CAB, bev=0.006)
    box(f'K_BackHandle{i}', (0.16, 0.025, 0.018), V((x, KIT.y + BCY - 0.325, 0.74)), M_HAND, bev=0.004)
box('K_BackTop', (3.7, 0.64, 0.04), KIT + V((-0.6, BCY - 0.01, 0.88)), M_TOP)
ph_group('vintage_electric_kettle', KIT + V((-1.1, BCY + 0.05, 0.90)), yaw=20, scale=1.0)
ph_group('potted_plant_01', KIT + V((0.45, BCY + 0.08, 0.90)), yaw=0, scale=0.9)
ph_group('wooden_cutting_board', KIT + V((-0.35, BCY + 0.12, 0.90)), yaw=80, scale=1.0)
ph_group('ceramic_vase_01', KIT + V((-1.75, BCY + 0.05, 0.90)), yaw=0, scale=1.0)
# upper wall cabinets left of the window
box('K_WallCab', (2.2, 0.35, 0.7), KIT + V((-1.1, 1.07, 2.05)), M_CAB)
for i in range(4):
    x = KIT.x - 2.2 + i * 0.55 + 0.275
    box(f'K_WallDoor{i}', (0.52, 0.02, 0.66), V((x, KIT.y + 0.885, 2.05)), M_CAB, bev=0.006)
# the island (between MAIN and the camera): worktop at 0.92 m, back edge at y=-0.22
ISL_Y0 = -0.22; ISL_D = 0.66; ISL_TOP = 0.92
box('K_IslandCab', (2.0, ISL_D - 0.06, 0.88), KIT + V((0, ISL_Y0 - ISL_D / 2, 0.44)), M_CAB)
for i in range(3):
    x = KIT.x - 0.66 + i * 0.66
    box(f'K_IslDoor{i}', (0.62, 0.02, 0.72), V((x, KIT.y + ISL_Y0 - ISL_D + 0.02, 0.45)), M_CAB, bev=0.006)
    box(f'K_IslHandle{i}', (0.18, 0.025, 0.018), V((x, KIT.y + ISL_Y0 - ISL_D - 0.0, 0.76)), M_HAND, bev=0.004)
box('K_IslandTop', (2.1, ISL_D + 0.04, 0.04), KIT + V((0, ISL_Y0 - ISL_D / 2, ISL_TOP - 0.02)), M_TOP)
ph_group('bananas', KIT + V((-0.62, ISL_Y0 - 0.38, ISL_TOP)), yaw=30, scale=1.0)
ph_group('food_apple_01', KIT + V((-0.42, ISL_Y0 - 0.48, ISL_TOP)), yaw=0, scale=1.0)
ph_group('food_apple_01', KIT + V((-0.36, ISL_Y0 - 0.36, ISL_TOP)), yaw=70, scale=1.0)
# kitchen lights: big soft key from the window side, fill from the camera side, a warm bounce
def area(name, loc, tgt, size, energy, col, coll_):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = energy; ld.color = srgb(col)
    l_ = OB.new(name, ld); coll_.objects.link(l_); l_.location = loc
    l_.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); l_.visible_camera = False; return l_
area('K_Key', KIT + V((1.6, -1.2, 2.5)), KIT + V((0, 0, 1.2)), 2.0, 900, '#FFF4E6', C_K)
area('K_Fill', KIT + V((-1.8, -2.2, 1.8)), KIT + V((0, 0, 1.2)), 2.5, 500, '#E6F2FF', C_K)
area('K_Win', KIT + V((WX, 1.15, WZ)), KIT + V((0, -0.5, 1.0)), 1.0, 250, '#CFEFFF', C_K)
area('K_Top', KIT + V((0, -0.3, 2.8)), KIT + V((0, -0.3, 0)), 2.5, 220, '#FFFFFF', C_K)   # softer top light: MAIN's hair reads dark

# ================================================================== props
# ---- the mug (white, DA KRAS FILMS logo), on the island; a hand copy swaps in at the grab
M_MUG = mat_basic('Mug_White', '#F7F7F4', rough=0.25, coat=0.4)
M_COF = mat_basic('Mug_Coffee', '#4A2A17', rough=0.15)
def make_mug(name):
    bm = bmesh.new(); r0, r1, h = 0.042, 0.038, 0.10
    prof = [(0.0, 0.0), (r0 - 0.004, 0.0), (r0, 0.004), (r0, h), (r1, h), (r1, 0.008), (0.0, 0.008)]
    vs = [bm.verts.new((x, 0, z)) for x, z in prof]
    ed = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + ed, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=40)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = OB.new(name, me); C_PR.objects.link(o); me.materials.append(M_MUG)
    for p_ in me.polygons: p_.use_smooth = True
    o.modifiers.new('Sub', 'SUBSURF').levels = 1
    # handle (torus arc) on +X
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0065, major_segments=24, minor_segments=10,
                                     location=(0.046, 0, 0.052), rotation=(math.radians(90), 0, 0))
    hd = bpy.context.active_object; hd.name = name + '_Handle'; link_to(hd, C_PR); hd.parent = o; hd.data.materials.append(M_MUG)
    for p_ in hd.data.polygons: p_.use_smooth = True
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.0375, fill_type='NGON', location=(0, 0, 0.088))
    cf = bpy.context.active_object; cf.name = name + '_Coffee'; link_to(cf, C_PR); cf.parent = o; cf.data.materials.append(M_COF)
    # logo decal on -Y (the side facing the camera), curved: a 12-segment strip at radius + 1 mm
    im = bpy.data.images.load(os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'), check_existing=True)
    lm = bpy.data.materials.get('Mug_Logo')
    if lm is None:
        lm = bpy.data.materials.new('Mug_Logo'); lm.use_nodes = True; N = lm.node_tree.nodes; L = lm.node_tree.links
        t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; pr = N['Principled BSDF']
        L.new(t.outputs['Color'], pr.inputs['Base Color']); pr.inputs['Roughness'].default_value = 0.3
        mx = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent')
        L.new(t.outputs['Alpha'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(pr.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N['Material Output'].inputs[0])
    aspect = im.size[0] / max(1, im.size[1]); wdt = 1.6; hgt = min(0.06, 0.043 * wdt / aspect * 2.0)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); n = 16; R_ = r0 + 0.0012; vs2 = []
    for i in range(n + 1):
        a = -math.pi / 2 - wdt / 2 + wdt * i / n
        vs2.append((bm.verts.new((R_ * math.cos(a), R_ * math.sin(a), 0.05 - hgt / 2)), bm.verts.new((R_ * math.cos(a), R_ * math.sin(a), 0.05 + hgt / 2))))
    for i in range(n):
        f_ = bm.faces.new((vs2[i][0], vs2[i + 1][0], vs2[i + 1][1], vs2[i][1]))
        for lp, (u, v) in zip(f_.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): lp[uv].uv = (u, v)
    me2 = bpy.data.meshes.new(name + '_Logo'); bm.to_mesh(me2); bm.free(); lo = OB.new(name + '_Logo', me2); C_PR.objects.link(lo); lo.parent = o
    me2.materials.append(lm)
    return o
MUG = make_mug('Mug')
MUG_H = make_mug('MugHand')
# ---- kidney dish (steel lathe, oval) on the Mayo tray
M_DISH = mat_basic('Dish_Steel', '#E6EBF2', rough=0.38, metal=1.0)
def kidney(name, coll_):
    bm = bmesh.new()
    prof = [(0.0, 0.0), (0.06, 0.0), (0.085, 0.012), (0.10, 0.035), (0.106, 0.040), (0.103, 0.042), (0.096, 0.036), (0.08, 0.014), (0.0, 0.004)]
    vs = [bm.verts.new((x, 0, z)) for x, z in prof]; ed = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + ed, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=48)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    for v in bm.verts:
        v.co.x *= 1.7; v.co.y *= 0.95
        v.co.y += 0.035 * math.cos(v.co.x / 0.18 * math.pi) - 0.02          # kidney bend
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); coll_.objects.link(o); me.materials.append(M_DISH)
    for p_ in me.polygons: p_.use_smooth = True
    o.modifiers.new('Sub', 'SUBSURF').levels = 1
    return o
# Mayo stand moved next to OLDER's right hand (x=-0.66, y=-0.50)
MAYO_OBJS = [o for o in OB if o.name.startswith('Mayo_')]
MAYO_OLD = V(sc['MAYO'])
MAYO_NEW = V((-0.66, -0.50, 0.0))
for o in MAYO_OBJS:
    if o.parent is None: o.location += MAYO_NEW - MAYO_OLD
vl.update()
TRAY_TOP = sc['TRAY_TOP']
tw = OB.get('Mayo_Towel')
TOW_Z = max((tw.matrix_world @ V(c)).z for c in tw.bound_box) if tw else TRAY_TOP
DISH = kidney('KidneyDish', C_PR); DISH.location = V((MAYO_NEW.x + 0.02, MAYO_NEW.y + 0.04, TOW_Z + 0.001)); DISH.rotation_euler = (0, 0, math.radians(90))
# real-scale clamps for the OR: whole (1998 tray, final loop), the two tarnished pieces in the dish (2016), the piece in OLDER's hand
RSC = 0.66
TCL, TCL_O = clamp_obj('TrayClamp', C_PR, RSC)
TRAY_SLOT = V((MAYO_NEW.x - 0.10, MAYO_NEW.y + 0.04, TOW_Z + 0.0015))
TCL.location = TRAY_SLOT; TCL.rotation_euler = (0, 0, math.radians(-12))
DPA, _ = clamp_obj('DishPieceA', C_PR, RSC, M_STEEL_OLD)        # jaws piece (already in the dish), along the dish's long axis
OB['DishPieceA_H'].hide_render = True; OB['DishPieceA_H'].hide_viewport = True
DPA.location = DISH.location + V((0.008, -0.035, 0.006)); DPA.rotation_euler = (0, 0, math.radians(185))
DPB, _ = clamp_obj('DishPieceB', C_PR, RSC, M_STEEL_OLD)        # handles piece (lowered in by OLDER at f1440)
OB['DishPieceB_J'].hide_render = True; OB['DishPieceB_J'].hide_viewport = True
DPB.location = DISH.location + V((-0.004, 0.058, 0.007)); DPB.rotation_euler = (0, 0, math.radians(4))
HPB, _ = clamp_obj('HandPieceB', C_PR, RSC, M_STEEL_OLD)
OB['HandPieceB_J'].hide_render = True; OB['HandPieceB_J'].hide_viewport = True
# ---- the empty slot on the 1998 tray towel: a clamp silhouette (flattened copy), emission red pulse
SLOT, SLOT_O = clamp_obj('Dev_TraySlot', C_DEV, RSC)
SLOT.location = TRAY_SLOT + V((0, 0, -0.0007)); SLOT.rotation_euler = TCL.rotation_euler.copy(); SLOT.scale = (RSC * 1.06, RSC * 1.06, 0.05)

# ---- surgical field: a skin window (peach patch) in the drape over the abdomen with the incision + stitches
DR = OB['BodyDrape']
for o in [o for o in OB if o.name.startswith('DrapeArch')]:
    o.hide_render = True; o.hide_viewport = True     # SUR's anaesthesia arch sat over the abdomen field
vl.update()
def drape_top(x, y):
    """top surface z of the drape at (x, y) via a downward ray"""
    dg = bpy.context.evaluated_depsgraph_get(); e = DR.evaluated_get(dg)
    Mi = DR.matrix_world.inverted(); o_ = Mi @ V((x, y, 3.0)); d_ = (Mi.to_3x3() @ V((0, 0, -1))).normalized()
    hit, loc, n, i = e.ray_cast(o_, d_)
    return (DR.matrix_world @ loc).z if hit else 1.2
INC_Y = 0.30                                                  # incision centre (abdomen) along the table
PZ = drape_top(0.0, INC_Y)
print('DRAPE TOP at incision', PZ)
M_FIELD = mat_basic('Field_Skin', '#E9A47C', rough=0.4)
M_SUT = mat_basic('Suture', '#1F2E6B', rough=0.35)
M_INC = mat_basic('Incision', '#B44A4A', rough=0.35)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=24, size=1)
FLD = bpy.context.active_object; FLD.name = 'Field_Window'; link_to(FLD, C_PR)
FLD.scale = (0.20, 0.30, 1); bpy.ops.object.transform_apply(scale=True)
for v in FLD.data.vertices:
    w = FLD.matrix_world @ v.co
    v.co.z = drape_top(w.x, w.y + INC_Y) + 0.004
    v.co.y += INC_Y
FLD.data.materials.append(M_FIELD)
for p_ in FLD.data.polygons: p_.use_smooth = True
# incision line along the table axis
def ribbon(name, pts, w, mat, lift=0.0015):
    bm = bmesh.new(); prev = None
    for i, p in enumerate(pts):
        a = bm.verts.new(p + V((-w / 2, 0, lift))); b = bm.verts.new(p + V((w / 2, 0, lift)))
        if prev: bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); C_PR.objects.link(o); me.materials.append(mat); return o
INC_PTS = [V((0.0, INC_Y - 0.12 + 0.24 * i / 20, drape_top(0.0, INC_Y - 0.12 + 0.24 * i / 20) + 0.004)) for i in range(21)]
INC = ribbon('Field_Incision', INC_PTS, 0.004, M_INC)
STITCH = []
for i in range(9):
    y = INC_Y - 0.10 + 0.20 * i / 8; z = drape_top(0.0, y) + 0.0055
    bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.0011, major_segments=16, minor_segments=6, location=(0, y, z),
                                     rotation=(0, math.radians(90), 0))
    st_ = bpy.context.active_object; st_.name = f'Field_Stitch{i}'; link_to(st_, C_PR); st_.data.materials.append(M_SUT); st_.scale = (1, 1, 0.45)
    STITCH.append(st_)
LAST_ST = STITCH[-1]
# suture thread: from the last stitch to SECOND's pinch (hook to an empty driven by the hand; 2-point poly curve)
th_c = bpy.data.curves.new('SutureThread', 'CURVE'); th_c.dimensions = '3D'; th_c.bevel_depth = 0.0009; th_c.bevel_resolution = 2
spl = th_c.splines.new('POLY'); spl.points.add(1)
TH = OB.new('SutureThread', th_c); C_PR.objects.link(TH); th_c.materials.append(M_SUT)
TH_A = OB.new('Thread_A', None); C_PR.objects.link(TH_A); TH_A.location = LAST_ST.location.copy()
TH_B = OB.new('Thread_B', None); C_PR.objects.link(TH_B)
for k_, e_ in ((0, TH_A), (1, TH_B)):
    hk = TH.modifiers.new(f'Hook{k_}', 'HOOK'); hk.object = e_
spl.points[0].co = (0, 0, 0, 1); spl.points[1].co = (0, 0, 0, 1)
# hook vertex assignment needs edit mode indices
bpy.context.view_layer.objects.active = TH
for k_ in (0, 1):
    TH.modifiers[f'Hook{k_}'].vertex_indices_set([k_])

# ---- sticker card (car accident): white rounded card + a mini wrecked car (Sketchfab CC-BY, Azakha), floats over MAIN
CARD = OB.new('Dev_Card', None); C_DEV.objects.link(CARD)
bpy.ops.mesh.primitive_plane_add(size=1); cd_ = bpy.context.active_object; cd_.name = 'Dev_CardFace'; link_to(cd_, C_DEV)
cd_.scale = (0.30, 0.22, 1); bpy.ops.object.transform_apply(scale=True); bevel_all(cd_, 0.03, 4)
cd_.modifiers['Bevel'].affect = 'VERTICES'
M_CARD = mat_basic('Dev_CardMat', '#7FD0FF', rough=0.5); cd_.data.materials.append(M_CARD)
bpy.ops.mesh.primitive_plane_add(size=1); cb_ = bpy.context.active_object; cb_.name = 'Dev_CardBorder'; link_to(cb_, C_DEV)
cb_.scale = (0.33, 0.25, 1); bpy.ops.object.transform_apply(scale=True); bevel_all(cb_, 0.04, 4); cb_.modifiers['Bevel'].affect = 'VERTICES'
cb_.data.materials.append(emit_mat('Dev_CardWhite', '#FFFFFF', 2.2)); cb_.location = (0, 0, -0.002)
for o in (cd_, cb_):
    o.parent = CARD; o.rotation_euler = (math.radians(90), 0, 0)
WR_R, WR_M = import_glb(os.path.join(SCR, 'assets', 'wreck.glb'), C_DEV, 'Dev_Wreck', target_size=0.36, axis='max', ground=True)
WR_R.parent = CARD; WR_R.location = (0.0, -0.02, -0.14); WR_R.rotation_euler = (0, 0, math.radians(-30))
for o in WR_M:
    for s_ in o.material_slots:
        if s_.material and 'Principled BSDF' in s_.material.node_tree.nodes:
            pb_ = s_.material.node_tree.nodes['Principled BSDF']; pb_.inputs['Roughness'].default_value = max(0.35, pb_.inputs['Roughness'].default_value)


# ================================================================== crash flashback set (1 s, "after a car accident"), at CR
CR = V((-40.0, 0.0, 0.0)); C_CR = coll('SET_CR')
M_ROAD = mat_basic('CR_Asphalt', '#4B4F57', rough=0.7); M_LINE = mat_basic('CR_Line', '#F2F2EE', rough=0.5)
M_KERB = mat_basic('CR_Kerb', '#C9C4BA', rough=0.6); M_GRASS = mat_basic('CR_Grass', '#5DBB4A', rough=0.8)
def crbox(name, size, loc, mat, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True); link_to(o, C_CR); o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 2)
    return o
crbox('CR_Road', (40, 9, 0.05), CR + V((0, 0, -0.025)), M_ROAD)
for i in range(-8, 9):
    crbox(f'CR_Dash{i}', (1.4, 0.14, 0.006), CR + V((i * 2.6, 0, 0.003)), M_LINE)
for sy in (-1, 1):
    crbox(f'CR_Kerb{sy}', (40, 0.3, 0.16), CR + V((0, sy * 4.65, 0.08)), M_KERB, 0.02)
    crbox(f'CR_Grass{sy}', (40, 12, 0.05), CR + V((0, sy * 10.8, 0.05)), M_GRASS)
# aqua sky backdrop (no clouds): big emissive gradient plane far behind
bpy.ops.mesh.primitive_plane_add(size=1); sky = bpy.context.active_object; sky.name = 'CR_Sky'; link_to(sky, C_CR)
sky.scale = (120, 60, 1); sky.rotation_euler = (math.radians(90), 0, 0); sky.location = CR + V((0, 30, 20))
sm = bpy.data.materials.new('CR_SkyMat'); sm.use_nodes = True; N = sm.node_tree.nodes; L = sm.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0])
cr_ = N.new('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1); cr_.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
L.new(sx.outputs['Y'], cr_.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.4
L.new(cr_.outputs[0], em.inputs[0]); L.new(em.outputs[0], N['Material Output'].inputs[0]); sky.data.materials.append(sm)
for nm, loc, rot, size, en in (('CR_Sun', (-6, -8, 12), None, 6, 2500), ('CR_Fill', (6, -10, 5), None, 8, 900)):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.size = size; ld.energy = en; l_ = OB.new(nm, ld); C_CR.objects.link(l_)
    l_.location = CR + V(loc); l_.rotation_euler = (CR + V((0, 0, 0.6)) - l_.location).to_track_quat('-Z', 'Y').to_euler(); l_.visible_camera = False
CAR_A, CAR_AM = import_glb(os.path.join(SCR, 'assets', 'wreck.glb'), C_CR, 'CR_CarA', target_size=4.4, axis='max', ground=True)
def red_paint(m):
    if not m or not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: return False
    pb_ = m.node_tree.nodes['Principled BSDF']; c = pb_.inputs['Base Color'].default_value
    img = pb_.inputs['Base Color'].links
    return (not img) and c[0] > 0.2 and c[0] > 1.6 * c[1]
M_BLUE = mat_basic('CR_BluePaint', '#2E6FD8', rough=0.35, coat=0.6)
CAR_B, CAR_BM = import_glb(os.path.join(SCR, 'assets', 'wreck.glb'), C_CR, 'CR_CarB', target_size=4.4, axis='max', ground=True)
for o in CAR_AM + CAR_BM:
    for s_ in o.material_slots:
        if s_.material and 'Principled BSDF' in s_.material.node_tree.nodes:
            pb_ = s_.material.node_tree.nodes['Principled BSDF']; pb_.inputs['Roughness'].default_value = max(0.35, pb_.inputs['Roughness'].default_value)
for o in CAR_BM:
    for s_ in o.material_slots:
        if s_.material and red_paint(s_.material): s_.link = 'OBJECT'; s_.material = M_BLUE
vl.update()
# the model's front points to -X: A (MAIN's red car) is turned to drive +X, its crumpled nose into the left flank of B (blue)
CAR_A.location += CR + V((-1.55, -0.2, 0)); CAR_A.rotation_euler = (0, 0, math.radians(186))
CAR_B.location += CR + V((1.6, 0.6, 0)); CAR_B.rotation_euler = (0, 0, math.radians(84))
# debris: a few glass/plastic chips scattered by the impact
M_GLASS = mat_basic('CR_Glass', '#CFEFFF', rough=0.15, metal=0.0)
rr = random.Random(7)
for i in range(18):
    crbox(f'CR_Chip{i}', (0.06 + rr.random() * 0.08, 0.04 + rr.random() * 0.06, 0.008), CR + V((-0.6 + rr.random() * 2.4, -1.2 + rr.random() * 2.2, 0.004)),
          M_GLASS if i % 2 else M_LINE).rotation_euler = (0, 0, rr.random() * 3.1)

# ---- OR wall clock (Poly Haven CC0), hands spin for "three hours"
CLK, CLK_O = ph_group('wall_clock', V((-3.42, 0.9, 2.15)), yaw=90, scale=1.6, coll_=coll('SET_A'))
CLK.rotation_euler = (math.radians(90), 0, math.radians(90))

# ================================================================== monitors
def img_load(p):
    return bpy.data.images.load(p, check_existing=True)
def screen_mat(name, imgs):
    """emission screen; imgs list -> 'SEL' value picks (0..n-1, CONSTANT), 'REV' wipes image k+1 in from the top"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); col = None
    rev = N.new('ShaderNodeValue'); rev.name = 'REV'; rev.outputs[0].default_value = 1.0
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sx.inputs[0])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; L.new(sx.outputs['Y'], gt.inputs[0])
    om = N.new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; L.new(rev.outputs[0], om.inputs[1]); L.new(om.outputs[0], gt.inputs[1])
    texs = []
    for p in imgs:
        t = N.new('ShaderNodeTexImage'); t.image = img_load(p); L.new(tc.outputs['UV'], t.inputs['Vector']); texs.append(t)
    col = texs[0].outputs['Color']
    if len(texs) > 1:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(gt.outputs[0], mx.inputs['Factor'])
        L.new(texs[0].outputs['Color'], mx.inputs[6]); L.new(texs[1].outputs['Color'], mx.inputs[7]); col = mx.outputs[2]
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.6; L.new(col, e.inputs['Color'])
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m
TEX = os.path.join(SCR, 'tex')
BOOM = OB['BoomMon_Screen']
vit_mat = OB['VitalsMon_Screen'].data.materials[0]
VIT_IMG = vit_mat.node_tree.nodes['IMG'].image if 'IMG' in vit_mat.node_tree.nodes else None
xm = screen_mat('Boom_Xray', [VIT_IMG.filepath_raw if False else os.path.join(TEX, 'xray_whole.png'), os.path.join(TEX, 'xray_broken.png')])
_t0 = [n for n in xm.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
if VIT_IMG: _t0.image = VIT_IMG
xm_rev = xm.node_tree.nodes['REV'].outputs[0]
BOOM.data.materials.clear(); BOOM.data.materials.append(xm)
for f_, v in ((1, 0.0), (1062, 0.0), (1100, 1.0), (1661, 1.0), (1662, 0.0), (FEND, 0.0)):
    xm_rev.default_value = v; xm_rev.keyframe_insert('default_value', frame=f_)
# ward monitor: the vitals material (ECG) instead of SUR's brain graphics
WMS = OB['WardMon_Screen']; WMS.data.materials.clear(); WMS.data.materials.append(vit_mat)
MP = vit_mat.node_tree.nodes.get('MAP'); TI = vit_mat.node_tree.nodes.get('IMG')
if MP and TI:
    TI.extension = 'REPEAT'
    MP.inputs['Location'].default_value = (0, 0, 0); MP.inputs['Location'].keyframe_insert('default_value', frame=1)
    MP.inputs['Location'].default_value = (-FEND / 60 * 0.25, 0, 0); MP.inputs['Location'].keyframe_insert('default_value', frame=FEND)
    for fc in iter_fcurves(vit_mat.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

exec(open(os.path.join(HERE, 'perf.py')).read())
exec(open(os.path.join(HERE, 'devices.py')).read())
exec(open(os.path.join(HERE, 'camera.py')).read())
