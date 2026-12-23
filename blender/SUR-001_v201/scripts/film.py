"""SUR-001 v201 stage 2: the film.  blender -b set.blend --python film.py -- RIGS_DIR ASSETS_DIR OUT.blend
Cast (MAIN patient, OLDER neurosurgeon, SECOND assisting doctor), props (knife, gauze, drapes, blanket, bandage, caps, masks),
the cross-section (section.py), monitors, then perf.py (acting), devices.py (highlights), camera.py (one camera) + render settings.
Timing: plan blender/director/plans/SUR-001_PLAN.md (script-timed, frames 1-5301 @60 fps)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
from props import *
import section, hairfix_main

A = sys.argv[sys.argv.index('--') + 1:]
RIGS, AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
TX = os.path.join(AS, 'tex')
FEND = 5301
V = Vector; OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
TOP = sc['TOP']; WARD = V(sc['WARD']); SC0 = V(sc['SC0'])
C_CH = coll('CHAR'); C_PR = coll('PROPS'); C_DEV = coll('DEVICES')
SH = {1: (1, 202), 2: (203, 381), 3: (382, 607), 4: (608, 853), 5: (854, 1100), 6: (1101, 1412), 7: (1413, 1592), 8: (1593, 1749),
      9: (1750, 2062), 10: (2063, 2532), 11: (2533, 2892), 12: (2893, 3341), 13: (3342, 3521), 14: (3522, 3924), 15: (3925, 4150),
      16: (4151, 4644), 17: (4645, FEND)}
P_IN, P_OUT, P_WARD = 1800, 2510, 3540        # portal frames (last frame before the switch for IN/WARD, first OR frame for OUT)
OR_PREP = 2505                                  # room swapped to the prepped state while the camera is inside the monitor
WARD_F = 3541
sc['FEND'] = FEND

def hide_ranges(o, vis_ranges):
    show_ranges(o, vis_ranges, FEND)
    for ch in o.children_recursive:
        if ch.type in ('MESH', 'CURVE', 'LIGHT'): show_ranges(ch, vis_ranges, FEND)

def obj_center(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); vs = [e.matrix_world @ v.co for v in e.data.vertices]
    return sum(vs, V()) / len(vs)

def yawM(deg): return Matrix.Rotation(math.radians(deg), 3, 'Z')

# ================================================================== cast
MR, MRIG, MBODY, MC = append_char(os.path.join(RIGS, 'Main_rig.blend'), 'Main', C_CH, 'MAIN_ROOT')
hairfix_main.apply()
OR_, ORIG, OBODY, OC = append_char(os.path.join(RIGS, 'Older_rig.blend'), 'Older', C_CH, 'OLDER_ROOT')
SR, SRIG, SBODY, SC_ = append_char(os.path.join(RIGS, 'Second_rig.blend'), 'Second', C_CH, 'SECOND_ROOT')
IKM = add_ik(MRIG, C_CH, 'M'); IKO = add_ik(ORIG, C_CH, 'O'); IKS = add_ik(SRIG, C_CH, 'S')
vl.update()
def hips_z(rig): return (rig.matrix_world @ rig.pose.bones[P + 'Hips'].head).z
HZ_M, HZ_O, HZ_S = hips_z(MRIG), hips_z(ORIG), hips_z(SRIG)

# ---- scrubs: royal blue recolour of OLDER's cardigan/trousers and SECOND's hoodie/joggers (shading kept from luminance)
def scrubify(mname, hexc='#2C5FB3', fac=1.0):
    m = bpy.data.materials.get(mname)
    if not m or not m.use_nodes: return
    N = m.node_tree.nodes; L = m.node_tree.links; Pn = N.get('Principled BSDF')
    if Pn is None: return
    lk = [l for l in L if l.to_node == Pn and l.to_socket.name == 'Base Color']
    if not lk: Pn.inputs['Base Color'].default_value = (*srgb(hexc), 1); return
    src = lk[0].from_socket
    bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.02
    mr.inputs['From Max'].default_value = 0.55; mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.15
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mul.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mul.inputs[7])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = fac
    L.new(src, mx.inputs[6]); L.new(mul.outputs[2], mx.inputs[7]); L.new(mx.outputs[2], Pn.inputs['Base Color'])
for mn_ in ('Older_Shirt', 'Older_Trousers', 'Second_Shirt', 'Second_Trousers'):
    scrubify(mn_, '#2E63B8' if mn_.startswith('Older') else '#3A78C9')
# the Second rig's maroon recolour node sits before the principled; scrubify multiplies after it (blue wins)

# ---- MAIN's gown in the ward: tee recolour driven by a scene property (0 = mustard tee, 1 = pale blue gown)
sc['gown'] = 0.0
mt = bpy.data.materials['Main_Shirt']
for n in mt.node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        n.inputs['Use Original'].default_value = 0.0
        n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)
        dr = n.inputs['Shirt Colour'].driver_add('default_value')
        for i, fc in enumerate(dr):
            v_ = fc.driver.variables.new(); v_.name = 'g'; v_.targets[0].id_type = 'SCENE'; v_.targets[0].id = sc; v_.targets[0].data_path = '["gown"]'
            a_, b_ = srgb('#C9961E')[i] if i < 3 else 1.0, srgb('#A9CBE6')[i] if i < 3 else 1.0
            fc.driver.expression = f'{a_:.4f} + ({b_:.4f} - {a_:.4f}) * g'
for f, v in ((1, 0.0), (WARD_F - 1, 0.0), (WARD_F, 1.0)):
    sc['gown'] = v; sc.keyframe_insert('["gown"]', frame=f)
for fc in iter_fcurves(sc.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ================================================================== props on MAIN's head (built at rest pose, then bone-parented)
sc.frame_set(1); vl.update()
eyeR = obj_center(OB['Main_Eye_R']); eyeL = obj_center(OB['Main_Eye_L'])
KD = V((-math.cos(math.radians(15)) * math.cos(math.radians(10)), math.sin(math.radians(10)), math.sin(math.radians(15)))).normalized()
ENTRY = eyeR + V((0.012, 0, 0))
KPV, KN = make_knife(os.path.join(AS, 'sf', 'knife.glb'), C_PR)
KPV.name = 'Knife_HeadPivot'; KN.name = 'Knife_Head'
KPV.matrix_world = KD.to_track_quat('Y', 'Z').to_matrix().to_4x4(); KPV.location = ENTRY - KD * 0.035
vl.update(); KNIFE_REST_MW = KPV.matrix_world.copy()          # head-space reference for the S17 ghost
parent_to_bone(KPV, MRIG, 'Head')
gauze = mat_basic('Gauze', '#F7F5EE', 0.85)
PAD = pad_ellipsoid('EyePad', C_PR, eyeR + V((0.016, -0.003, 0.002)), V((1, -0.25, 0.05)), 0.026, 0.021, 0.010, gauze)
parent_to_bone(PAD, MRIG, 'Head')
RING = torus('GauzeRing', 0.017, 0.0065, C_PR, gauze)
RING.matrix_world = KD.to_track_quat('Z', 'Y').to_matrix().to_4x4(); RING.location = ENTRY - KD * 0.014
parent_to_bone(RING, MRIG, 'Head')
# ward: eye pad (bigger, taped) + head bandage band, shown from WARD_F
PAD2 = pad_ellipsoid('WardEyePad', C_PR, eyeR + V((0.016, -0.004, 0.003)), V((1, -0.3, 0.05)), 0.030, 0.024, 0.011, gauze)
parent_to_bone(PAD2, MRIG, 'Head')
def head_band(name, z0, z1, grow, mat):
    """a bandage band round the head: convex hull of the hair+body slice, grown outward, extruded z0..z1"""
    pts = []
    for nm in ('Main_Body', 'Main_Hair'):
        o = OB[nm].evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts += [(o.matrix_world @ v.co) for v in o.data.vertices]
    sl = [(p.x, p.y) for p in pts if z0 - 0.01 < p.z < z1 + 0.01]
    sl = sorted(set((round(x, 4), round(y, 4)) for x, y in sl))
    def cross(o_, a_, b_): return (a_[0] - o_[0]) * (b_[1] - o_[1]) - (a_[1] - o_[1]) * (b_[0] - o_[0])
    lo, up = [], []
    for p_ in sl:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p_) <= 0: lo.pop()
        lo.append(p_)
    for p_ in reversed(sl):
        while len(up) >= 2 and cross(up[-2], up[-1], p_) <= 0: up.pop()
        up.append(p_)
    h = lo[:-1] + up[:-1]; cx = sum(p[0] for p in h) / len(h); cy = sum(p[1] for p in h) / len(h)
    bm = bmesh.new(); ring0 = []; ring1 = []
    for x, y in h:
        d_ = V((x - cx, y - cy, 0)); d_ = d_ + d_.normalized() * grow
        ring0.append(bm.verts.new((cx + d_.x, cy + d_.y, z0))); ring1.append(bm.verts.new((cx + d_.x, cy + d_.y, z1)))
    n = len(h)
    for i in range(n):
        bm.faces.new((ring0[i], ring0[(i + 1) % n], ring1[(i + 1) % n], ring1[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); C_PR.objects.link(o)
    sub = o.modifiers.new('Sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    so = o.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.006; so.offset = 1
    for p_ in o.data.polygons: p_.use_smooth = True
    o.data.materials.append(mat); return o
BAND = head_band('HeadBandage', eyeR.z + 0.045, eyeR.z + 0.080, 0.002, gauze)
parent_to_bone(BAND, MRIG, 'Head')
hide_ranges(KPV, [(1, OR_PREP - 1)]); hide_ranges(RING, [(1, 3521)]); hide_ranges(PAD, [(1, 3521)])
hide_ranges(PAD2, [(WARD_F, FEND)]); hide_ranges(BAND, [(WARD_F, FEND)])

# ---- the free knife (world-keyed; from OR_PREP it is drawn back by OLDER's hand), same mesh data
KF_PV = OB.new('Knife_FreePivot', None); C_PR.objects.link(KF_PV)
KF = OB.new('Knife_Free', KN.data); C_PR.objects.link(KF); KF.parent = KF_PV
hide_ranges(KF_PV, [(OR_PREP, 3521)])

# ---- surgical caps (OLDER, SECOND: shrinkwrapped domes on the hair, rigid on the head) + masks (prepped state only)
scrubcap = mat_basic('ScrubCap', '#3C79C8', 0.85)
maskm = mat_basic('Mask', '#9FD4E8', 0.8)
def head_top(rig, hair):
    vl.update(); o = OB[hair].evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs = [o.matrix_world @ v.co for v in o.data.vertices]; zt = max(v.z for v in vs)
    top = [v for v in vs if v.z > zt - 0.03]; c = sum(top, V()) / len(top); return c, zt
def bouffant(name, hair, rig, z_lo, grow=1.10):
    vl.update(); o = OB[hair].evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs = [o.matrix_world @ v.co for v in o.data.vertices if (o.matrix_world @ v.co).z > z_lo]
    mn = V([min(v[i] for v in vs) for i in range(3)]); mx = V([max(v[i] for v in vs) for i in range(3)]); c = (mn + mx) / 2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24); cp = bpy.context.active_object; cp.name = name
    bm = bmesh.new(); bm.from_mesh(cp.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context='VERTS'); bm.to_mesh(cp.data); bm.free()
    for v in cp.data.vertices: v.co.z = max(v.co.z, 0.0)
    cp.scale = ((mx.x - mn.x) / 2 * grow, (mx.y - mn.y) / 2 * grow, (mx.z - z_lo) * grow * 1.02); cp.location = (c.x, c.y, z_lo)
    so = cp.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.004
    for p_ in cp.data.polygons: p_.use_smooth = True
    cp.data.materials.append(scrubcap); link_to(cp, C_PR); parent_to_bone(cp, rig, 'Head'); return cp
def recolour_saturated(mname, hexc):
    m = bpy.data.materials.get(mname); N = m.node_tree.nodes; L = m.node_tree.links; Pn = N.get('Principled BSDF')
    lk = [l for l in L if l.to_node == Pn and l.to_socket.name == 'Base Color']
    if not lk: return
    src = lk[0].from_socket
    hsv = N.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L.new(src, hsv.inputs[0])
    mk = N.new('ShaderNodeMapRange'); L.new(hsv.outputs[1], mk.inputs['Value']); mk.inputs['From Min'].default_value = 0.12; mk.inputs['From Max'].default_value = 0.22
    sh = N.new('ShaderNodeMapRange'); L.new(hsv.outputs[2], sh.inputs['Value']); sh.inputs['To Min'].default_value = 0.6; sh.inputs['To Max'].default_value = 1.6
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mul.inputs[6].default_value = (*srgb(hexc), 1); L.new(sh.outputs['Result'], mul.inputs[7])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mk.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(mul.outputs[2], mx.inputs[7])
    L.new(mx.outputs[2], Pn.inputs['Base Color'])
recolour_saturated('Older_Hair', '#3C79C8')          # tweed cap -> scrub-blue cap (white hair untouched)
recolour_saturated('Older_Shirt', '#2E63B8')         # the scarf stripes
for tag, rig, body, hair in (('O', ORIG, OBODY, 'Older_Hair'), ('S', SRIG, SBODY, 'Second_Hair')):
    if tag == 'S':
        eS = [obj_center(OB[n]) for n in ('Second_Eye_L', 'Second_Eye_R')]
        bouffant('S_ScrubCap', hair, rig, (eS[0].z + eS[1].z) / 2 + 0.045, grow=1.20)
    eyes = [obj_center(OB[n]) for n in (f'{"Older" if tag == "O" else "Second"}_Eye_L', f'{"Older" if tag == "O" else "Second"}_Eye_R')]
    ec = (eyes[0] + eyes[1]) / 2
    mk = shrink_patch(f'{tag}_Mask', C_PR, body, ec + V((0.02, 0, -0.075)), V((1, 0, -0.15)), 0.070, 0.050, 0.006, maskm,
                      up=V((0, 0, 1)), res=36)
    parent_to_bone(mk, rig, 'Head')
    hide_ranges(mk, [(OR_PREP, 3521)])

# ---- nitrile gloves for the doctors in the OR (hand-weighted vertices -> colour attribute mask, switched off in the ward)
sc['gloves'] = 1.0
for f, v in ((1, 1.0), (WARD_F - 1, 1.0), (WARD_F, 0.0)): sc['gloves'] = v; sc.keyframe_insert('["gloves"]', frame=f)
for fc in iter_fcurves(sc.animation_data.action):
    if 'gloves' in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
for body_, mname in ((OBODY, 'Older_Skin'), (SBODY, 'Second_Skin')):
    me = body_.data; gi = [g.index for g in body_.vertex_groups if 'Hand' in g.name]
    fa = [g.index for g in body_.vertex_groups if g.name.endswith('ForeArm') or 'ForeArmTwist' in g.name]
    at = me.color_attributes.new('glove', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if g.group in gi) + 0.6 * sum(g.weight for g in v.groups if g.group in fa)
        w = min(1.0, w * 1.4); at.data[v.index].color = (w, w, w, 1)
    m = bpy.data.materials[mname]; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    lk = [l for l in L if l.to_node == Pn and l.to_socket.name == 'Base Color']
    src = lk[0].from_socket if lk else None
    atn = N.new('ShaderNodeAttribute'); atn.attribute_name = 'glove'
    mr = N.new('ShaderNodeMapRange'); L.new(atn.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.6
    gv = N.new('ShaderNodeValue'); gv.name = 'GLOVES'
    d = gv.outputs[0].driver_add('default_value'); vv = d.driver.variables.new(); vv.name = 'g'
    vv.targets[0].id_type = 'SCENE'; vv.targets[0].id = sc; vv.targets[0].data_path = '["gloves"]'; d.driver.expression = 'g'
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mu.inputs[0]); L.new(gv.outputs[0], mu.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mu.outputs[0], mx.inputs['Factor'])
    if src: L.new(src, mx.inputs[6])
    mx.inputs[7].default_value = (*srgb('#86A9E6'), 1); L.new(mx.outputs[2], Pn.inputs['Base Color'])

# ================================================================== drapes (OR prepped) + blanket (ward): shrinkwrapped sheets
def sheet(name, body_objs, center, sx, sy, offset, mat, res=60, drop=0.0):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); C_PR.objects.link(o)
    o.scale = (sx, sy, 1); o.location = center + V((0, 0, 0.6))
    for i, t in enumerate(body_objs):
        sw = o.modifiers.new(f'SW{i}', 'SHRINKWRAP'); sw.target = t; sw.wrap_method = 'PROJECT'; sw.use_project_z = True
        sw.use_negative_direction = True; sw.use_positive_direction = False; sw.offset = offset; sw.cull_face = 'OFF'
    sm = o.modifiers.new('Smooth', 'CORRECTIVE_SMOOTH'); sm.iterations = 12; sm.factor = 0.8; sm.use_only_smooth = True
    so = o.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.006
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(mat); return o

# ================================================================== cross-section stage (Set C)
SEC = section.build(SC0, AS, bpy.data.collections['SET_C'], KN)

# ================================================================== monitors: image switching via an image-sequence of stills
def img(n): return bpy.data.images.load(os.path.join(TX, n), check_existing=True)
def screen_switch(screen_obj, keys, mix_sweep=None):
    """keys: [(frame, image_name)] -> one image node per image, a chain of Mix nodes keyed CONSTANT."""
    m = screen_obj.data.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links; E = N['E']; MP = N['MAP']
    names = []
    for f, n in keys:
        if n not in names: names.append(n)
    texs = {}
    for n in names:
        t = N.new('ShaderNodeTexImage'); t.image = img(n) if not n.startswith('@') else bpy.data.images[n[1:]]
        t.extension = 'EXTEND'; L.new(MP.outputs[0], t.inputs['Vector']); texs[n] = t
    out = texs[names[0]].outputs['Color']; sels = {}
    for n in names[1:]:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'SEL_' + n
        L.new(out, mx.inputs[6]); L.new(texs[n].outputs['Color'], mx.inputs[7]); out = mx.outputs[2]; sels[n] = mx
    L.new(out, E.inputs['Color'])
    for n, mx in sels.items():
        for f, kn in keys:
            # an image is "on" from its key until the next key; later images in the chain override earlier ones
            pass
    # key: at each switch frame, set factor 1 for the chosen image and every later chain image to 0
    order = names
    for i, (f, n) in enumerate(keys):
        idx = order.index(n)
        for j, nn in enumerate(order[1:], start=1):
            v = 1.0 if j == idx else (0.0 if j > idx else (sels[nn].inputs['Factor'].default_value))
            if j < idx: v = 0.0
            sels[nn].inputs['Factor'].default_value = 1.0 if j == idx else 0.0
            sels[nn].inputs['Factor'].keyframe_insert('default_value', frame=f)
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in iter_fcurves(m.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return m
BOOM_S = OB['BoomMon_Screen']; WARD_S = OB['WardMon_Screen']; VIT_S = OB['VitalsMon_Screen']
# portal stills are rendered by portal.py into //portal_in.exr / //portal_out.exr; placeholders now
for nm in ('portal_in', 'portal_out'):
    im_ = bpy.data.images.new(nm, 64, 64, float_buffer=True); im_.generated_color = (0.3, 0.6, 0.8, 1)
img('vitals_portrait.png') if os.path.exists(os.path.join(TX, 'vitals_portrait.png')) else None
screen_switch(BOOM_S, [(1, 'vitals_portrait.png'), (1288, 'ct_portrait.png'), (1593, '@portal_in'), (P_OUT - 2, '@portal_out'),
                       (3470, 'brain_grey.png')])
screen_switch(WARD_S, [(1, 'brain_grey.png'), (3835, 'brain_q.png'), (3902, 'brain_grey.png'), (4400, 'brain_q.png'),
                       (5113, 'brain_l1.png'), (5137, 'brain_l2.png'), (5161, 'brain_l3.png')])
# ECG trace scroll on the vitals monitor (UV offset keyed linear: the trace moves)
for s_ in (VIT_S,):
    MP = s_.data.materials[0].node_tree.nodes['MAP']; t = s_.data.materials[0].node_tree.nodes['IMG']; t.extension = 'REPEAT'
    MP.inputs['Location'].default_value = (0, 0, 0); MP.inputs['Location'].keyframe_insert('default_value', frame=1)
    MP.inputs['Location'].default_value = (-FEND / 60 * 0.25, 0, 0); MP.inputs['Location'].keyframe_insert('default_value', frame=FEND)
    for fc in iter_fcurves(s_.data.materials[0].node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

exec(open(os.path.join(HERE, 'perf.py')).read())
exec(open(os.path.join(HERE, 'devices.py')).read())
exec(open(os.path.join(HERE, 'camera.py')).read())
