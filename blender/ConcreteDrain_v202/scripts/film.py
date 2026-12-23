"""ConcreteDrain v201 stage 2: the film.  blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR OUT.blend
Adds MAIN (the homeowner), the wheelbarrow pour (metaball concrete stream, box fill, the pipe chase), the plug,
erosion trickle, sinkhole crumble, the section flows/dashes/plug/back-up, the rain + flood + ripples, the mosquito swarm,
the county truck, the notice stake, the $300/DAY counter; then perf.py (performance), comp.py (devices + grade) and
cam.py (camera, render settings, save)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from clib import *
from char import *
import char as CH

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
WRIG_FILE = os.path.abspath(A[3])          # WOMAN (cast_nl) rig
PH = os.path.join(AS, 'ph')
FEND = 2455
V = Vector
rnd = random.Random(2201)
sc = bpy.context.scene; vl = bpy.context.view_layer
OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
vl.layer_collection.children['LIB'].exclude = False
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES')
C_LIB = bpy.data.collections['LIB']
ZL = 0.17; SX = 300.0; TRUNK_Z = -1.9; PIPE_Z = -1.0
def W_(x, y, z): return V((x, y, z))

# ================================================================== beats (frame = 1 + round(t*60))
B = {1: (1, 68), 2: (69, 169), 3: (170, 246), 4: (247, 372), 5: (373, 534), 6: (535, 610), 7: (611, 779), 8: (780, 1000),
     9: (1001, 1111), 10: (1112, 1336), 11: (1337, 1436), 12: (1437, 1519), 13: (1520, 1668), 14: (1669, 1811),
     15: (1812, 2047), 16: (2048, 2228), 17: (2229, FEND)}

# ================================================================== materials
def concrete_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; P.inputs['Base Color'].default_value = (*srgb('#6E7173'), 1)
    P.inputs['Roughness'].default_value = 0.16; P.inputs['Specular IOR Level'].default_value = 0.6
    P.inputs['Coat Weight'].default_value = 0.25; P.inputs['Coat Roughness'].default_value = 0.08
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38.0; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = (*srgb('#5E6164'), 1); cr.color_ramp.elements[1].color = (*srgb('#86898B'), 1)
    L.new(cr.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.004
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    # 'Dry' value (0 wet -> 1 hardened): roughness 0.16 -> 0.85, coat off, lighter colour
    dv = N.new('ShaderNodeValue'); dv.name = 'Dry'; dv.outputs[0].default_value = 0.0
    rr = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.16; rr.inputs['To Max'].default_value = 0.85
    L.new(rr.outputs['Result'], P.inputs['Roughness'])
    cw = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], cw.inputs['Value']); cw.inputs['To Min'].default_value = 0.25; cw.inputs['To Max'].default_value = 0.0
    L.new(cw.outputs['Result'], P.inputs['Coat Weight'])
    return m
M_WET = concrete_mat('ConcreteWet')          # stream, tray load, box fill (dries in B4 / B7)
M_PLUG_SEC = concrete_mat('ConcreteSection')
def key_dry(m, keys):
    s = m.node_tree.nodes['Dry'].outputs[0]
    for f, v in keys:
        s.default_value = v; s.keyframe_insert('default_value', frame=f)
key_dry(M_WET, [(1, 0.0), (335, 0.0), (368, 1.0)])
key_dry(M_PLUG_SEC, [(1, 1.0)])

def water_mat(name, col='#3C8FA8', flow=False, emit=0.0, rough=0.03):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; P.inputs['Base Color'].default_value = (*srgb(col), 1); P.inputs['Roughness'].default_value = rough
    P.inputs['Specular IOR Level'].default_value = 0.55; P.inputs['Coat Weight'].default_value = 0.4
    if emit:
        P.inputs['Emission Color'].default_value = (*srgb(col), 1); P.inputs['Emission Strength'].default_value = emit
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'FlowMap'; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 6.0; wv.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.name = 'Ripple'; bp.inputs['Strength'].default_value = 0.18; bp.inputs['Distance'].default_value = 0.02
    L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m
def key_flow(m, f0, f1, axis=0, speed=1.5):
    mp = m.node_tree.nodes['FlowMap']
    for f in (f0, f1):
        loc = [0.0, 0.0, 0.0]; loc[axis] = -speed * (f - f0) / 60.0
        mp.inputs['Location'].default_value = loc; mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    set_interp(m.node_tree, 'LINEAR')

# ================================================================== MAIN
# MAIN (the neighbour) and WOMAN (the homeowner)
M_ROOT, M_RIG, M_BODY = append_grafter(RIG, C_CH)
M_ROOT.name = 'Main_ROOT'
M_IKT = add_ik(M_RIG, C_CH)
def append_woman(blend, target_coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Woman']
    c = bpy.data.collections['Woman']; target_coll.children.link(c)
    rig = OB['Woman_Rig']; body = OB['Woman_Body']
    root = OB.new('Woman_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    vl.update()
    T = {}
    for s_, S_ in (('R', 'Right'), ('L', 'Left')):
        tgt = OB['Woman_IK_' + s_]; po = OB['Woman_Pole_' + s_]
        for e in (tgt, po):
            mw = e.matrix_world.copy(); e.parent = None; e.matrix_world = mw
        ik = rig.pose.bones['mixamorig:' + S_ + 'ForeArm'].constraints['IK']; cr = rig.pose.bones['mixamorig:' + S_ + 'Hand'].constraints['HandRot']
        ik.target = tgt; ik.pole_target = po; ik.influence = 0.0; cr.target = tgt; cr.influence = 0.0
        T[s_] = (tgt, po, ik, cr)
    for o in c.all_objects:
        if o.animation_data: o.animation_data_clear()
    rig.parent = root
    return root, rig, body, T
W_ROOT, W_RIG, W_BODY, W_IKT = append_woman(WRIG_FILE, C_CH)
print('WOMAN appended', W_RIG.name, len(W_RIG.pose.bones))
# the pose-library hands are keyed by perf.py; here only the objects

# ================================================================== wheelbarrow: pivot at the wheel axle, tips (handles up) about X
WB = OB['Wheelbarrow']
for o in [WB] + list(WB.children_recursive): link_to(o, C_FX)
AXLE_L = V((0.0, -0.52, 0.218))                  # in the barrow's own (grounded) space, wheel toward -Y
WB_PIV = OB.new('WB_Pivot', None); C_FX.objects.link(WB_PIV); WB_PIV.empty_display_size = 0.2
AXLE_W = V((0.0, 1.12, ZL + 0.218 - 0.038 + 0.012))   # wheel resting against the rim's back edge
WB_PIV.location = AXLE_W
WB.parent = WB_PIV; WB.location = V(WB.location) - AXLE_L
GRIP_L = {'R': V((-0.25, 0.655, 0.565)), 'L': V((0.25, 0.655, 0.565))}   # handle grips in barrow space (R = his right = -X)
LIP_L = V((0.0, -0.40, 0.50))
def wb_theta_keys(keys):
    for f, th in keys:
        WB_PIV.rotation_euler = (math.radians(th), 0, 0); WB_PIV.keyframe_insert('rotation_euler', frame=f)
# tip: lifting at the hook, pour 40 deg, shake, lower (off camera in B4), parked by the bags from 361 (hidden 361-2455 except B5-B7 parked)
wb_theta_keys([(1, 20), (30, 34), (60, 41), (120, 42), (150, 44), (200, 43), (246, 44), (300, 38), (340, 6), (360, 0)])
def wbM(f):
    sc.frame_set(f); vl.update(); return WB.matrix_world.copy()
def wb_world(f, p_local):
    """barrow-space point -> world at frame f (barrow space = grounded asset space)"""
    sc.frame_set(f); vl.update()
    return WB_PIV.matrix_world @ (p_local - AXLE_L)
# after 361: parked beside the cement bags (constant jump while the camera is in the pipe)
for f, loc, rz in ((360, AXLE_W, 0.0), (361, V((2.25, 1.75, ZL + 0.218 - 0.038 + 0.012)), math.radians(-35))):
    WB_PIV.location = loc; WB_PIV.keyframe_insert('location', frame=f)
    e = WB_PIV.rotation_euler.copy(); WB_PIV.rotation_euler = (math.radians(0) if f >= 361 else e.x, 0, rz); WB_PIV.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(WB_PIV.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (360,): k.interpolation = 'CONSTANT'
# hide the barrow outside B1-B7 street time
for o in [WB] + list(WB.children_recursive):
    show_ranges(o, [(1, 779), (1520, 1668)])
# DA KRAS FILMS stencil on the tray side (text, painted white), readable f1-200
def text_obj(name, body, size, col, coll_, extrude=0.0, emit=0.0, font=None, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    fp = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
    if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp, check_existing=True)
    o = OB.new(name, cu); coll_.objects.link(o)
    m = mat_basic(name + '_M', col, 0.5, emit=emit) if not emit else emit_mat(name + '_M', col, emit)
    cu.materials.append(m); return o
LOGO = text_obj('WB_Logo', 'DA KRAS FILMS', 0.055, '#F2F2F2', C_FX)
LOGO.parent = WB_PIV; LOGO.location = V((0.272, 0.02, 0.40)) - AXLE_L; LOGO.rotation_euler = (math.radians(90), 0, math.radians(90))
show_ranges(LOGO, [(1, 779)])

# ================================================================== concrete: tray load, stream (metaballs), box fill, pipe chase
def metaball(name, res=0.014, thr=0.6):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.03; mb.render_resolution = res; mb.threshold = thr
    o = OB.new(name, mb); C_FX.objects.link(o); mb.materials.append(M_WET); return o, mb
TRAY, tray_mb = metaball('TrayLoad')
TRAY.parent = WB_PIV
for p, r, s in (((0, 0.05, 0.45), 0.22, (1.3, 1.6, 0.7)), ((0, -0.18, 0.49), 0.17, (1.2, 1.3, 0.65)), ((0.06, 0.25, 0.46), 0.14, (1.1, 1.2, 0.6))):
    e = tray_mb.elements.new(); e.type = 'ELLIPSOID'; e.co = V(p) - AXLE_L; e.radius = r; e.size_x, e.size_y, e.size_z = s
# load drains as the pour goes (scale down toward the front lip, keyed on element radii)
for i, e in enumerate(tray_mb.elements):
    for f, k in ((1, 1.0), (60, 0.95), (180, 0.6), (246, 0.35), (300, 0.12), (330, 0.0)):
        e.radius = [0.22, 0.17, 0.14][i] * max(0.001, k); e.keyframe_insert('radius', frame=f)
show_ranges(TRAY, [(1, 360)])
STREAM, st_mb = metaball('ConcreteStream', 0.012)
NS = 64
for i in range(NS):
    e = st_mb.elements.new(); e.type = 'BALL'; e.radius = 0.001
def FILL_TOP(f):
    # a low puddle while the concrete runs into the pipe (the camera dives in at 247-276), then the box fills (300-360)
    if f < 300: return -1.35 + 0.18 * min(1.0, max(0.0, (f - 25) / 275.0))
    return -1.17 + (0.155 + 1.17) * min(1.0, (f - 300) / 60.0) ** 0.9
def stream_pts(f):
    """points along the concrete tongue: tray lip -> over the lip -> fall to the fill level inside the box"""
    lip = wb_world(f, LIP_L)
    a = lip + V((0, 0.05, -0.02)); b = lip + V((0, -0.06, -0.10))
    zf = FILL_TOP(f)
    c = V((0.0, 0.88, max(zf + 0.05, -1.3)))
    pts = []
    for k in range(NS):
        t = k / (NS - 1)
        if t < 0.25:
            u = t / 0.25; p = a.lerp(b, u)
        else:
            u = (t - 0.25) / 0.75
            p = V((b.x, b.y + (c.y - b.y) * min(1, u * 1.5), b.z + (c.z - b.z) * u ** 1.3))
        pts.append(p)
    return pts
for f in range(1, 341, 2):
    pts = stream_pts(f)
    on = 1.0 if f < 300 else max(0.0, 1 - (f - 300) / 30.0)
    for k, e in enumerate(st_mb.elements):
        t = k / (NS - 1)
        wob = 0.008 * math.sin(f * 0.35 + k * 1.7)
        e.co = STREAM.matrix_world.inverted() @ (pts[k] + V((wob, 0, 0)))
        r0 = 0.105 - 0.035 * t + 0.012 * math.sin(f * 0.21 + k)
        # the tongue reaches the lip in the hook (f1-20), then a continuous glugging stream
        reach = min(1.0, (f + 6) / 26.0)
        e.radius = max(0.001, r0 * on * (1.0 if t <= reach else 0.0))
        e.keyframe_insert('co', frame=f); e.keyframe_insert('radius', frame=f)
show_ranges(STREAM, [(1, 345)])
# box fill (rises), top surface wet -> hard
FILL = None
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = V(((v.co.x) * 1.27, 0.13 + (v.co.y + 0.5) * 0.86, (v.co.z + 0.5)))
me = bpy.data.meshes.new('BoxFill'); bm.to_mesh(me); bm.free(); me.materials.append(M_WET)
FILL = OB.new('BoxFill', me); C_FX.objects.link(FILL); FILL.location = (0, 0, -1.35)
md = FILL.modifiers.new('Disp', 'DISPLACE'); tx = bpy.data.textures.new('FillNoise', 'CLOUDS'); tx.noise_scale = 0.08; md.texture = tx; md.strength = 0.012
bevel_all(FILL, 0.02, 3)
for f in list(range(1, 366, 4)) + [366]:
    FILL.scale = (1, 1, max(0.002, FILL_TOP(f) + 1.35)); FILL.keyframe_insert('scale', frame=f)
# pipe chase (B4): concrete column in the pipe advances toward the lens, then stops and hardens
CH_ = bpy.data.meshes.new('PipeFill'); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.292, radius2=0.292, depth=1.0)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'X'))
for v in bm.verts: v.co.y += 0.5
bm.to_mesh(CH_); bm.free(); CH_.materials.append(M_WET)
PFILL = OB.new('PipeFill', CH_); C_FX.objects.link(PFILL); PFILL.location = (0, 1.08, PIPE_Z)
cap = bpy.data.meshes.new('PipeFillCap'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=0.292)
bm.to_mesh(cap); bm.free(); cap.materials.append(M_WET)
for p_ in cap.polygons: p_.use_smooth = True
PCAP = OB.new('PipeFillCap', cap); C_FX.objects.link(PCAP)
md = PCAP.modifiers.new('Disp', 'DISPLACE'); md.texture = tx; md.strength = 0.06
def pipe_len(f): return 0.02 + 3.4 * min(1.0, max(0.0, (f - 268) / 72.0)) ** 0.8
for f in range(262, 346, 3):
    L_ = pipe_len(f)
    PFILL.scale = (1, L_, 1); PFILL.keyframe_insert('scale', frame=f)
    PCAP.location = (0, 1.08 + L_, PIPE_Z); PCAP.scale = (1, 0.32 + 0.12 * math.sin(f * 0.4), 1)
    PCAP.keyframe_insert('location', frame=f); PCAP.keyframe_insert('scale', frame=f)
show_ranges(PFILL, [(262, 372)]); show_ranges(PCAP, [(262, 372)])

# ================================================================== the grate, lifted off, leaning on the bags; the plug top later reads as hard
gr_me = bpy.data.meshes.new('Grate'); bm = bmesh.new()
def bar(bm, mn, mx):
    g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g['verts']: v.co = V([mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)])
bar(bm, (-0.72, -0.5, 0), (0.72, -0.44, 0.04)); bar(bm, (-0.72, 0.44, 0), (0.72, 0.5, 0.04))
bar(bm, (-0.72, -0.5, 0), (-0.66, 0.5, 0.04)); bar(bm, (0.66, -0.5, 0), (0.72, 0.5, 0.04))
for i in range(13):
    x = -0.6 + i * 0.1; bar(bm, (x - 0.015, -0.46, 0.0), (x + 0.015, 0.46, 0.035))
bm.to_mesh(gr_me); bm.free()
gr_me.materials.append(mat_basic('CastIron', '#3B3D3F', 0.45, metal=0.85))
GRATE = OB.new('Grate', gr_me); C_FX.objects.link(GRATE); bevel_all(GRATE, 0.004, 1)
GRATE.location = (-2.3, 3.6, ZL + 0.005); GRATE.rotation_euler = (0, 0, math.radians(12))

# ================================================================== erosion trickle (B5, the belief): water + soil crumbs running into the box
M_TRICK = water_mat('Trickle', '#5AA9C8', emit=0.0, rough=0.05)
tr = bpy.data.meshes.new('Trickle'); bm = bmesh.new(); vs = []
path = [V((1.42, 0.62, ZL + 0.005)), V((1.18, 0.6, ZL + 0.003)), V((0.95, 0.58, ZL - 0.002)), V((0.79, 0.57, ZL + 0.0)), V((0.66, 0.57, ZL - 0.02)), V((0.6, 0.57, -0.1))]
for i, p in enumerate(path):
    w = 0.05 + 0.02 * math.sin(i)
    vs.append((bm.verts.new(p + V((0, -w, 0))), bm.verts.new(p + V((0, w, 0)))))
for i in range(len(vs) - 1):
    bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
bm.to_mesh(tr); bm.free(); tr.materials.append(M_TRICK)
TRICK = OB.new('Trickle', tr); C_FX.objects.link(TRICK); TRICK.modifiers.new('Sub', 'SUBSURF').levels = 2
key_flow(M_TRICK, 393, 534, 0, -2.0)
show_ranges(TRICK, [(393, 534)])
CRUMBS = []
cm_ = mat_basic('SoilCrumb', '#5B3F28', 0.9)
for k in range(16):
    me = bpy.data.meshes.new('Crumb%d' % k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.008, 0.016))
    for v in bm.verts: v.co *= V((1, rnd.uniform(0.7, 1.2), rnd.uniform(0.6, 0.9)))
    bm.to_mesh(me); bm.free(); me.materials.append(cm_)
    o = OB.new('Crumb%d' % k, me); C_FX.objects.link(o); CRUMBS.append(o)
    ph = rnd.uniform(0, 1); oy = rnd.uniform(-0.035, 0.035)
    for f in range(393, 535, 4):
        t = ((f - 393) / 75.0 + ph) % 1.0
        seg = t * (len(path) - 1); i = min(int(seg), len(path) - 2); u = seg - i
        p = path[i].lerp(path[i + 1], u) + V((0, oy, 0.008))
        o.location = p; o.rotation_euler = (f * 0.2 + k, f * 0.13, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    show_ranges(o, [(393, 534)])

# ================================================================== sinkhole crumble (B6): pebbles slide into the hole
SINKC = V((1.65, 0.70))
peb_m = mat_basic('Pebble', '#8A7A66', 0.7)
for k in range(9):
    me = bpy.data.meshes.new('Pebble%d' % k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(0.012, 0.025))
    for v in bm.verts: v.co *= V((1, rnd.uniform(0.7, 1.1), rnd.uniform(0.6, 0.9)))
    bm.to_mesh(me); bm.free(); me.materials.append(peb_m if k % 3 else cm_)
    o = OB.new('Pebble%d' % k, me); C_FX.objects.link(o)
    a = rnd.uniform(0, 6.28); r0 = rnd.uniform(0.30, 0.36)
    f0 = 545 + k * 6
    for f in range(535, 611, 3):
        t = max(0.0, min(1.0, (f - f0) / 26.0))
        r = r0 - (r0 - 0.06) * t ** 1.6
        x = SINKC.x + r * math.cos(a + t * 0.6); y = SINKC.y + r * math.sin(a + t * 0.6)
        rr = math.hypot(x - SINKC.x, y - SINKC.y)
        tt = max(0.0, min(1.0, (0.36 - rr) / 0.24)); z = ZL - 0.01 - 0.42 * (tt * tt * (3 - 2 * tt)) + 0.015
        o.location = (x, y, z); o.rotation_euler = (t * 7 + k, t * 4, 0)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    show_ranges(o, [(535, 779)])

# ================================================================== SECTION: flows, dashes, plug, back-up (B8-B12)
M_FLOW = water_mat('SecFlow', '#3FB6E6', emit=0.6, rough=0.05)
key_flow(M_FLOW, 780, 1520, 0, -1.8)
def half_strip_x(name, x0, x1, z, r, mat, h=0.55):
    """a water ribbon filling the bottom of a half pipe (open toward the camera) from x0 to x1, depth h*r"""
    bm = bmesh.new(); rows = []; segs = 12
    a0 = math.acos(1 - 2 * h)  # angle range around the bottom
    for j in range(41):
        x = x0 + (x1 - x0) * j / 40
        row = []
        for i in range(segs + 1):
            a = -a0 + 2 * a0 * i / segs
            row.append(bm.verts.new((x, (r - 0.02) * math.cos(a) * 0 + 0.01 + (r - 0.025) * (i / segs), z - (r - 0.02) * math.cos(a))))
        rows.append(row)
    for j in range(40):
        for i in range(segs):
            bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
    # flat top surface of the water
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = OB.new(name, me); C_FX.objects.link(o); return o
def water_slab(name, x0, x1, z0, z1, mat, y0=0.004, y1=0.40):
    bm = bmesh.new(); g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g['verts']: v.co = V((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = OB.new(name, me); C_FX.objects.link(o); return o
INLETS = [-24.0, -12.0, 0.0, 12.0]
# trunk water (bottom 40 % of the pipe) and riser trickles
TRUNK_W = water_slab('TrunkWater', SX - 30, SX + 40.5, TRUNK_Z - 0.40, TRUNK_Z - 0.12, M_FLOW)
RISER_W = []
for k, ix in enumerate(INLETS):
    o = water_slab('RiserWater_%d' % k, SX + ix - 0.06, SX + ix + 0.06, TRUNK_Z, -0.1, M_FLOW, 0.004, 0.25); RISER_W.append(o)
show_ranges(TRUNK_W, [(780, 1336)])
for o in RISER_W: show_ranges(o, [(800, 1336)])
# outfall spill into the pond (B10)
spill = water_slab('OutfallSpill', SX + 40.5, SX + 41.4, TRUNK_Z - 0.35, TRUNK_Z - 0.2, M_FLOW, 0.05, 0.55)
show_ranges(spill, [(1112, 1336)])
# the plug in the trunk just downstream of his inlet + in his riser (from B11)
PLUG_T = water_slab('PlugTrunk', SX + 0.0, SX + 2.6, TRUNK_Z - 0.40, TRUNK_Z + 0.40, M_PLUG_SEC, 0.006, 0.42)
PLUG_R = water_slab('PlugRiser', SX - 0.27, SX + 0.27, TRUNK_Z + 0.40, -0.05, M_PLUG_SEC, 0.006, 0.28)
for o in (PLUG_T, PLUG_R): show_ranges(o, [(1337, 1519)])
# B4 (282-372): the same cross-section, close on her inlet: the concrete runs down the riser and seals the trunk (director: readable seal)
M_SEAL = concrete_mat('ConcreteSeal'); key_dry(M_SEAL, [(1, 0.0), (340, 0.0), (372, 1.0)])
SEAL_R = water_slab('SealRiser', SX - 0.27, SX + 0.27, -1.0, 0.0, M_SEAL, 0.006, 0.28)
SEAL_R.data.transform(Matrix.Translation((0, 0, 0)))
SEAL_R.location = (0, 0, -0.05)                                   # mesh z in [-1, 0] -> scale z grows downward from the top
for f, h in ((265, 0.02), (292, 0.75), (318, -0.05 - (TRUNK_Z + 0.40))):   # stops at the trunk crown (no overlap: overlapping slabs rendered black)
    SEAL_R.scale = (1, 1, h); SEAL_R.keyframe_insert('scale', frame=f)
SEAL_T = water_slab('SealTrunk', 0.0, 1.0, TRUNK_Z - 0.40, TRUNK_Z + 0.40, M_SEAL, 0.006, 0.42)
SEAL_T.location = (SX - 0.27, 0, 0)
for f, w in ((310, 0.001), (330, 1.6), (352, 2.87)):
    SEAL_T.scale = (w, 1, 1); SEAL_T.keyframe_insert('scale', frame=f)
for o in (SEAL_R, SEAL_T): show_ranges(o, [(265, 372)])
show_ranges(SEAL_T, [(310, 372)])
# back-up (B12): upstream trunk fills to the crown, water rises up risers -24 and -12 toward the street
BACK_T = water_slab('BackupTrunk', SX - 30, SX - 0.02, TRUNK_Z - 0.40, TRUNK_Z + 0.40, M_FLOW, 0.006, 0.42)
show_ranges(BACK_T, [(1337, 1519)])
for f, s in ((1337, 0.45), (1400, 0.6), (1460, 1.0)):
    BACK_T.scale = (1, 1, s); BACK_T.keyframe_insert('scale', frame=f)
BACK_T.data.transform(Matrix.Translation((0, 0, -(TRUNK_Z - 0.40))))
BACK_T.location = (0, 0, TRUNK_Z - 0.40)
RISE = []
for k, ix in enumerate(INLETS[:2]):
    o = water_slab('RiseUp_%d' % k, SX + ix - 0.27, SX + ix + 0.27, 0.0, 1.0, M_FLOW, 0.006, 0.28)
    o.location = (0, 0, TRUNK_Z + 0.35)
    for f, h in ((1437, 0.01), (1500, 1.6), (1519, TRUNK_Z * -1 - 0.2)):
        o.scale = (1, 1, h); o.keyframe_insert('scale', frame=f)
    show_ranges(o, [(1437, 1519)]); RISE.append(o)
# dashed glowing path along all pipes (B9 device D7): emissive dashes moving downstream
M_DASH = emit_mat('DashCyan', '#38E8F0', 9.0)
DASHES = []
def dash_line(name, pts, n_per_m=2.2, f_on=1039, f_off=1111):
    tot = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)); n = max(2, int(tot * n_per_m))
    objs = []
    for k in range(n):
        me = bpy.data.meshes.new(name + '%d' % k); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.035, radius2=0.035, depth=0.22)
        bm.to_mesh(me); bm.free(); me.materials.append(M_DASH)
        o = OB.new(name + '%d' % k, me); C_DEV.objects.link(o); o.visible_shadow = False
        for f in range(f_on - 2, f_off + 2, 3):
            d = (k / n * tot + (f - f_on) / 60.0 * 1.4) % tot
            acc = 0.0
            for i in range(len(pts) - 1):
                sl = (pts[i + 1] - pts[i]).length
                if acc + sl >= d:
                    u = (d - acc) / sl; p = pts[i].lerp(pts[i + 1], u); dirv = (pts[i + 1] - pts[i]).normalized(); break
                acc += sl
            o.location = p; o.rotation_euler = dirv.to_track_quat('Z', 'Y').to_euler()
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        show_ranges(o, [(f_on, f_off)]); objs.append(o)
    return objs
for k, ix in enumerate(INLETS):
    DASHES += dash_line('DashR%d_' % k, [V((SX + ix, -0.02, -0.05)), V((SX + ix, -0.02, TRUNK_Z))], 2.4)
DASHES += dash_line('DashT_', [V((SX - 26, -0.02, TRUNK_Z)), V((SX + 40.6, -0.02, TRUNK_Z))], 1.2, 1039, 1336)

# ================================================================== street flood water + rain + ripples (B13-B17)
M_FLOOD = water_mat('Flood', '#4E8FA0', rough=0.02)
Pf = M_FLOOD.node_tree.nodes['Principled BSDF']
Pf.inputs['Transmission Weight'].default_value = 0.55; Pf.inputs['IOR'].default_value = 1.33
# rain ripples: a second, faster noise on the bump via 'Rain' value scaling the ripple strength
rip = M_FLOOD.node_tree.nodes['Ripple']
for f, s in ((1, 0.05), (1520, 0.05), (1530, 0.35), (1805, 0.35), (1830, 0.03), (FEND, 0.03)):
    rip.inputs['Strength'].default_value = s; rip.inputs['Strength'].keyframe_insert('default_value', frame=f)
key_flow(M_FLOOD, 1520, FEND, 1, 0.25)
fl = bpy.data.meshes.new('FloodWater'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=80, y_segments=40, size=1.0)
for v in bm.verts: v.co = V((v.co.x * 70, -4.0 + v.co.y * 18, 0))
bm.to_mesh(fl); bm.free(); fl.materials.append(M_FLOOD)
FLOOD = OB.new('FloodWater', fl); C_FX.objects.link(FLOOD)
for f, z in ((1, -0.25), (1520, -0.06), (1560, 0.02), (1620, 0.12), (1700, 0.215), (1790, 0.245), (FEND, 0.245)):
    FLOOD.location = (0, 0, z); FLOOD.keyframe_insert('location', frame=f)
show_ranges(FLOOD, [(1520, FEND)])
# the plugged inlet must read as hardened in the street (B5-B7, B13+): FILL keeps its top; flood covers it later
# rain: streak quads in a box that travels with the camera (GN in cam.py would be heavier); here 1800 thin quads
M_RAIN = bpy.data.materials.new('Rain'); M_RAIN.use_nodes = True
Nr = M_RAIN.node_tree.nodes; Lr = M_RAIN.node_tree.links
for n in list(Nr):
    if n.type == 'BSDF_PRINCIPLED': Nr.remove(n)
tr_ = Nr.new('ShaderNodeBsdfTransparent'); em_ = Nr.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (*srgb('#DDEEFF'), 1); em_.inputs['Strength'].default_value = 1.6
mx_ = Nr.new('ShaderNodeMixShader'); mx_.inputs['Fac'].default_value = 0.28
Lr.new(tr_.outputs[0], mx_.inputs[1]); Lr.new(em_.outputs[0], mx_.inputs[2]); Lr.new(mx_.outputs[0], Nr['Material Output'].inputs['Surface'])
rn = bpy.data.meshes.new('Rain'); bm = bmesh.new()
for k in range(2200):
    x = rnd.uniform(-9, 9); y = rnd.uniform(-9, 9); z = rnd.uniform(0, 6)
    w = 0.003; h = rnd.uniform(0.18, 0.32)
    a = bm.verts.new((x - w, y, z)); b_ = bm.verts.new((x + w, y, z)); c = bm.verts.new((x + w, y, z + h)); d = bm.verts.new((x - w, y, z + h))
    bm.faces.new((a, b_, c, d))
bm.to_mesh(rn); bm.free(); rn.materials.append(M_RAIN)
RAIN = OB.new('Rain', rn); C_FX.objects.link(RAIN); RAIN.visible_shadow = False
RAIN.visible_diffuse = False; RAIN.visible_glossy = False
# falls 9 m/s, wraps every 0.5 s (keyed saw), parked at the street centre near the camera targets
for f in range(1520, 1812, 30):
    RAIN.location = (0.0, -0.5, 0.0); RAIN.keyframe_insert('location', frame=f)
    RAIN.location = (0.0, -0.5, -4.3); RAIN.keyframe_insert('location', frame=f + 29)
for fc in iter_fcurves(RAIN.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
show_ranges(RAIN, [(1520, 1811)])
# world: overcast blend during the rain (bright but cool), sun dims
wn = sc.world.node_tree.nodes
for f, v in ((1, 0.0), (1505, 0.0), (1530, 0.8), (1800, 0.8), (1830, 0.0), (FEND, 0.0)):
    wn['RainMix'].inputs['Fac'].default_value = v; wn['RainMix'].inputs['Fac'].keyframe_insert('default_value', frame=f)
    wn['RainSky'].inputs['Fac'].default_value = v * 0.8; wn['RainSky'].inputs['Fac'].keyframe_insert('default_value', frame=f)
SUN = OB['Sun']
for f, e in ((1, 3.6), (1505, 3.6), (1530, 1.2), (1800, 1.2), (1830, 3.8), (FEND, 3.8)):
    SUN.data.energy = e; SUN.data.keyframe_insert('energy', frame=f)
for f, e in ((1, 0.55), (1505, 0.55), (1530, 0.95), (1800, 0.95), (1830, 0.55), (FEND, 0.55)):
    wn['BG_LIGHT'].inputs['Strength'].default_value = e; wn['BG_LIGHT'].inputs['Strength'].keyframe_insert('default_value', frame=f)

# ================================================================== mosquitoes: hero lander (B15 ECU) + swarm (instanced on keyed points)
MQ_ROOT = OB['MosquitoSrc']
mq_meshes = [o for o in MQ_ROOT.children_recursive if o.type == 'MESH']
for o in mq_meshes:
    vl.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    o.data = bpy.data.meshes.new_from_object(ev); o.modifiers.clear()
C_MQ = bpy.data.collections.new('MosqLib'); C_LIB.children.link(C_MQ)
mq_join = None
bpy.ops.object.select_all(action='DESELECT')
for o in mq_meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; link_to(o, C_MQ)
# normalise: centre at origin, body along +Y, 1.2 cm long
vl.update()
pts = [o.matrix_world @ v.co for o in mq_meshes for v in o.data.vertices]
cen = sum(pts, V()) / len(pts)
for o in mq_meshes:
    o.matrix_world = Matrix.Translation(-cen) @ o.matrix_world
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
M_MQ = mat_basic('MosquitoBody', '#2A2622', 0.5)
for o in mq_meshes:
    if not o.data.materials: o.data.materials.append(M_MQ)
bpy.ops.object.select_all(action='DESELECT')
for o in mq_meshes: o.select_set(True)
vl.objects.active = mq_meshes[0]; bpy.ops.object.join()
MQ_ONE = vl.objects.active; MQ_ONE.name = 'MosquitoMesh'
print('MOSQ tris', len(MQ_ONE.data.polygons))
# hero mosquito: scaled up instance that lands on the still water (B15 ECU, f1812-1890)
HERO_MQ = OB.new('HeroMosquito', None); HERO_MQ.instance_type = 'COLLECTION'; HERO_MQ.instance_collection = C_MQ; C_FX.objects.link(HERO_MQ)
NBX = 20.5
LAND = V((NBX + 1.25, 0.95, 0.245 + 0.004))
for f, p, rz in ((1812, LAND + V((-0.035, -0.012, 0.035)), 30), (1830, LAND + V((-0.02, -0.008, 0.02)), 20), (1846, LAND + V((-0.006, 0, 0.008)), 12),
                 (1856, LAND, 10), (1890, LAND, 10), (1905, LAND + V((0.02, 0.0, 0.05)), 0), (1925, LAND + V((0.15, 0.1, 0.35)), -20)):
    HERO_MQ.location = p; HERO_MQ.rotation_euler = (0, 0, math.radians(rz)); HERO_MQ.scale = (3.0, 3.0, 3.0)
    HERO_MQ.keyframe_insert('location', frame=f); HERO_MQ.keyframe_insert('rotation_euler', frame=f)
show_ranges(HERO_MQ, [(1812, 1930)])
# swarm: 320 instances on a mesh of points whose positions are keyed every 3 frames (a breathing cloud over the street lake)
SW_N = 650
swm = bpy.data.meshes.new('SwarmPts'); swm.vertices.add(SW_N); swm.update()
SWARM = OB.new('SwarmPts', swm); C_FX.objects.link(SWARM)
SWARM.instance_type = 'VERTS'; SWARM.show_instancer_for_render = False
for o in mq_meshes: pass
MQI = OB.new('MosqInst', None); MQI.instance_type = 'COLLECTION'; MQI.instance_collection = C_MQ; C_FX.objects.link(MQI)
MQI.parent = SWARM; MQI.scale = (7.0, 7.0, 7.0)
SW_C = V((NBX + 1.4, -2.2, 1.3))
seeds = [(rnd.uniform(0, 6.28), rnd.uniform(-1, 1), rnd.uniform(0.2, 1.0), rnd.uniform(0.6, 1.6)) for _ in range(SW_N)]
sk_basis = SWARM.shape_key_add(name='Basis')
def swarm_pos(i, f):
    a, zz, rr, sp = seeds[i]
    t = f / 60.0
    ang = a + sp * t * 2.2
    rad = (0.35 + 1.05 * rr) * (1 + 0.15 * math.sin(t * 2 + i))
    return SW_C + V((rad * math.cos(ang) * 1.5, rad * math.sin(ang) * 0.9, 0.55 * zz + 0.12 * math.sin(t * 5 + i * 0.7)))
frames_sw = list(range(1880, 2048, 4))
for f in frames_sw:
    k_ = SWARM.shape_key_add(name='f%d' % f, from_mix=False)
    gather = min(1.0, max(0.0, (f - 1880) / 30.0))
    for i in range(SW_N):
        p = swarm_pos(i, f)
        p = SW_C.lerp(p, 0.2 + 0.8 * gather) + V((0, 0, -0.9 * (1 - gather)))
        k_.data[i].co = p
for j, f in enumerate(frames_sw):
    kb = SWARM.data.shape_keys.key_blocks['f%d' % f]
    for ff, v in ((f - 4, 0.0), (f, 1.0), (f + 4, 0.0)):
        kb.value = v; kb.keyframe_insert('value', frame=ff)
show_ranges(SWARM, [(1880, 2047)]); show_ranges(MQI, [(1880, 2047)])

# ================================================================== county truck (B16) + notice stake + counter (B16-B17)
TRUCK = OB['CountyTruck']
# door decals on both sides, in the truck's local space (vertex bbox; the asset has stray far vertices, so use the 2nd-98th percentile)
vl.update()
_tm = [o for o in TRUCK.children_recursive if o.type == 'MESH']
def _rel(o):
    M = Matrix.Identity(4)
    while o is not None and o != TRUCK:
        M = o.matrix_local @ M; o = o.parent
    return M
_lp = [_rel(o) @ v.co for o in _tm for v in o.data.vertices]
def _pct(vals, q): vals = sorted(vals); return vals[int(q * (len(vals) - 1))]
TX0, TX1 = _pct([p.x for p in _lp], 0.01), _pct([p.x for p in _lp], 0.99)
TY0, TY1 = _pct([p.y for p in _lp], 0.02), _pct([p.y for p in _lp], 0.98)
TZ0, TZ1 = _pct([p.z for p in _lp], 0.01), _pct([p.z for p in _lp], 0.97)
print('TRUCK local bbox', TX0, TX1, TY0, TY1, TZ0, TZ1)
# drop stray vertices of the asset (far outside the body) and stand the wheels on the asphalt
import bmesh as _bm
for o in _tm:
    M = _rel(o); Mi = M.inverted(); b_ = _bm.new(); b_.from_mesh(o.data)
    bad = [v for v in b_.verts if not (TX0 - 0.3 <= (M @ v.co).x <= TX1 + 0.3 and TY0 - 0.3 <= (M @ v.co).y <= TY1 + 0.3 and TZ0 - 0.2 <= (M @ v.co).z <= TZ1 + 0.4)]
    _bm.ops.delete(b_, geom=bad, context='VERTS'); b_.to_mesh(o.data); b_.free()
    print('TRUCK stray verts removed', len(bad))
TRUCK_Z0 = 0.0 - TRUCK.scale.z * TZ0 - 0.5
TRUCK.rotation_euler = (0, 0, math.radians(-90))
for f, x in ((1, -60.0), (2040, -24.0), (2048, -20.0), (2082, -1.6), (2098, -0.3), (FEND, -0.3)):
    _cx, _cy = (TX0 + TX1) / 2, (TY0 + TY1) / 2; _s = TRUCK.scale.x   # root rotated -90 about Z: local (x, y) -> world (y, -x)
    TRUCK.location = (x - _s * _cy, -5.2 + _s * _cx, TRUCK_Z0); TRUCK.keyframe_insert('location', frame=f)
for fc in iter_fcurves(TRUCK.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
for o in [TRUCK] + list(TRUCK.children_recursive): show_ranges(o, [(2048, FEND)])
# white county paint over the red body + a door decal
for o in TRUCK.children_recursive:
    if o.type == 'MESH':
        for m in o.data.materials:
            if m and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
                P_ = m.node_tree.nodes['Principled BSDF']
                hs_ = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs_.inputs['Saturation'].default_value = 0.05; hs_.inputs['Value'].default_value = 1.9
                if P_.inputs['Base Color'].links:
                    src = P_.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(src, hs_.inputs['Color'])
                else:
                    hs_.inputs['Color'].default_value = P_.inputs['Base Color'].default_value
                m.node_tree.links.new(hs_.outputs['Color'], P_.inputs['Base Color'])
DECALS = []
for side, sg in (('A', 1), ('B', -1)):
    d_ = text_obj('TruckDecal' + side, 'COUNTY\nSTORMWATER', 0.065, '#FFFFFF', C_FX)
    d_.parent = TRUCK; d_.matrix_parent_inverse = Matrix.Identity(4)
    d_.location = ((TX1 + 0.004) if sg > 0 else (TX0 - 0.004), (TY0 + TY1) / 2 + 0.05, TZ0 + (TZ1 - TZ0) * 0.48)
    d_.rotation_euler = (math.radians(90), 0, math.radians(90 if sg > 0 else -90))
    show_ranges(d_, [(2048, FEND)]); DECALS.append(d_)
# notice stake by the plugged drain (planted between B15 and B16, off camera)
STAKE_P = V((-0.95, 0.72, ZL))
NOTICE_DIR = V((0.12, 1.0, 0)).normalized()        # notice faces the yard: MAIN reads it from the sidewalk
stk = bpy.data.meshes.new('Stake'); bm = bmesh.new(); g = bmesh.ops.create_cube(bm, size=1.0)
for v in g['verts']: v.co = V((v.co.x * 0.04, v.co.y * 0.04, (v.co.z + 0.5) * 1.05 - 0.1))
bm.to_mesh(stk); bm.free(); stk.materials.append(pbr('StakeWood', f'{PH}/weathered_plank_siding' if os.path.exists(f'{PH}/weathered_plank_siding') else f'{PH}/roof_planks', 2.0, coord='Object'))
STAKE = OB.new('Stake', stk); C_FX.objects.link(STAKE); STAKE.location = STAKE_P; bevel_all(STAKE, 0.006, 1)
NOTICE_IMG = os.path.join(AS, 'notice.png')
nb = bpy.data.meshes.new('Notice'); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
W2, H2 = 0.21, 0.297
vv = [bm.verts.new(p) for p in ((-W2 / 2, 0, -H2 / 2), (W2 / 2, 0, -H2 / 2), (W2 / 2, 0, H2 / 2), (-W2 / 2, 0, H2 / 2))]
fc_ = bm.faces.new(vv)
for lp, uv in zip(fc_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
bm.to_mesh(nb); bm.free()
M_NOTE = bpy.data.materials.new('NoticeMat'); M_NOTE.use_nodes = True
Nn = M_NOTE.node_tree.nodes; tex_n = Nn.new('ShaderNodeTexImage')
if os.path.exists(NOTICE_IMG): tex_n.image = bpy.data.images.load(NOTICE_IMG)
M_NOTE.node_tree.links.new(tex_n.outputs['Color'], Nn['Principled BSDF'].inputs['Base Color'])
Nn['Principled BSDF'].inputs['Roughness'].default_value = 0.55
nb.materials.append(M_NOTE)
NOTICE = OB.new('Notice', nb); C_FX.objects.link(NOTICE)
NOTICE.location = STAKE_P + V((0, 0, 0.78)) + NOTICE_DIR * 0.025
NOTICE.rotation_euler = (0, 0, math.atan2(NOTICE_DIR.y, NOTICE_DIR.x) + math.radians(90))
# plane normal is -Y local; rotate so the printed side faces NOTICE_DIR
NOTICE.rotation_euler = (V((0, -1, 0)).rotation_difference(NOTICE_DIR)).to_euler()
for o in (STAKE, NOTICE): show_ranges(o, [(2048, FEND)])
# counter: "$300 / DAY" rises from the water beside the plug, ticks $300 -> $1,200 (DAY 1-4)
CNT_P = V((1.05, 0.55, 0.62))
CNT = []
for k, (txt, f0, f1) in enumerate((('$300', 2262, 2350), ('$600', 2351, 2379), ('$900', 2380, 2410), ('$1,200', 2411, FEND))):
    o = text_obj('Counter_%d' % k, txt, 0.24, '#B6FF3A', C_DEV, extrude=0.02, emit=5.0); o.visible_glossy = False; o.visible_transmission = False
    o.location = CNT_P; o.rotation_euler = (math.radians(90), 0, 0)
    show_ranges(o, [(f0, f1)]); CNT.append(o)
    if k == 0:
        for f, z, s in ((2262, -0.1, 0.4), (2272, 0.68, 1.12), (2278, 0.62, 1.0)):
            o.location = (CNT_P.x, CNT_P.y, z); o.scale = (s, s, s); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    else:
        for f, s in ((f0, 1.25), (f0 + 6, 1.0)):
            o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
PERDAY = text_obj('Counter_perday', 'PER DAY', 0.085, '#FFFFFF', C_DEV, extrude=0.008, emit=3.0)
PERDAY.visible_glossy = False; PERDAY.visible_transmission = False
PERDAY.location = CNT_P + V((0, 0, -0.17)); PERDAY.rotation_euler = (math.radians(90), 0, 0)
show_ranges(PERDAY, [(2272, 2350)])
TOTAL = text_obj('Counter_total', 'TOTAL FINE', 0.085, '#FFFFFF', C_DEV, extrude=0.008, emit=3.0)
TOTAL.visible_glossy = False; TOTAL.visible_transmission = False
TOTAL.location = CNT_P + V((0, 0, -0.17)); TOTAL.rotation_euler = (math.radians(90), 0, 0)
show_ranges(TOTAL, [(2351, FEND)])
DAYS = []
for k, f0 in enumerate((2272, 2351, 2380, 2411)):
    o = text_obj('DayTag_%d' % k, 'DAY %d' % (k + 1), 0.07, '#FFD23A', C_DEV, extrude=0.006, emit=3.0)
    o.location = CNT_P + V((0, 0, 0.2)); o.rotation_euler = (math.radians(90), 0, 0); o.visible_glossy = False; o.visible_transmission = False
    show_ranges(o, [(f0, (2350, 2379, 2410, FEND)[k])]); DAYS.append(o)

ACT = {}
for ROLE, GROOT, RIGO, BODY, IKT, HS in (('HOME', W_ROOT, W_RIG, W_BODY, W_IKT, 1.68 / 1.78), ('NB', M_ROOT, M_RIG, M_BODY, M_IKT, 1.0)):
    exec(open(os.path.join(HERE, 'perf.py')).read())
exec(open(os.path.join(HERE, 'comp.py')).read())
