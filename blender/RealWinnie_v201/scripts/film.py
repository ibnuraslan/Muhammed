"""RealWinnie v201 (C28) stage 2: cast, costumes, bears, props, acting, devices, grade, camera.
blender -b set.blend --python film.py -- ASSETS_DIR MAIN_RIG.blend OLDER_RIG.blend VO.mp3 OUT.blend
Timed to the client VO (C28_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/RealWinnie_v201_PLAN.md."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import char as CH
from char import add_ik, key_ik, key_pose, grip

A = sys.argv[sys.argv.index('--') + 1:]
AS, MAINRIG, OLDRIG, VO, OUT = [os.path.abspath(a) for a in A[:5]]
V = Vector; OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
FEND = 2760
sc.frame_start, sc.frame_end = 1, FEND
sc.render.engine = 'CYCLES'
rnd = random.Random(2801)
XS = list(sc['X']); X = {k + 1: XS[k] for k in range(7)}
vl.layer_collection.children['LIB'].exclude = False
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES')
LIME, CYAN, CREAM = '#B6FF3A', '#38E8F0', '#FFF1C8'
r = math.radians
def upd(): vl.update()
def setf(f): sc.frame_set(int(f)); vl.update()

# ================================================================== beats (frames from the plan, timed to the VO words)
B = {1: (1, 94), 2: (95, 240), 3: (241, 525), 4: (526, 641), 5: (642, 743), 6: (744, 894), 7: (895, 1047), 8: (1048, 1149),
     9: (1150, 1242), 10: (1243, 1482), 11: (1483, 1845), 12: (1846, 2157), 13: (2158, 2391), 14: (2392, FEND)}
SH = {1: (1, 94), 2: (95, 240), 3: (241, 414), 31: (415, 525), 4: (526, 641), 5: (642, 743), 6: (744, 894), 7: (895, 1047),
      8: (1048, 1149), 9: (1150, 1242), 10: (1243, 1482), 11: (1483, 1845), 12: (1846, 2157), 13: (2158, 2391), 14: (2392, 2499), 141: (2500, FEND)}   # client rule Dec 28: NO end card; the film ends on the final action shot
SET_KEYS = [(1, 1), (415, 2), (744, 3), (895, 4), (1150, 5), (1846, 6), (2158, 7), (2500, 6)]   # ends on Christopher hugging his bear (no end card, client rule Dec 28)
for f, s in SET_KEYS:
    sc['setid'] = s; sc.keyframe_insert('["setid"]', frame=f)
for fc in iter_fcurves(sc.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def set_at(f): return [s for ff, s in SET_KEYS if ff <= f][-1]

# sun per set (keyed, CONSTANT at the switches): (elev, azimuth, energy, colour)
SUN = OB['Sun']
SUNK = {1: (16, 205, 3.6, '#FFD9A8'), 2: (48, 140, 4.2, '#FFF2DE'), 3: (50, 120, 4.2, '#FFF2DE'), 4: (58, 200, 5.2, '#FFF0DA'),
        5: (30, 160, 3.8, '#FFEBD0'), 6: (35, 195, 4.5, '#FFE7C4'), 7: (35, 195, 4.5, '#FFE2BA')}
for f, s in SET_KEYS:
    el, az, en, col = SUNK[s]
    SUN.rotation_euler = (r(90 - el), 0, r(az)); SUN.data.energy = en; SUN.data.color = srgb(col)
    SUN.keyframe_insert('rotation_euler', frame=f); SUN.data.keyframe_insert('energy', frame=f); SUN.data.keyframe_insert('color', frame=f)
set_interp(SUN, 'CONSTANT'); set_interp(SUN.data, 'CONSTANT')
# HDRI rotation for the hook: low golden sun behind the pines (rim light on the hunter)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass

# ================================================================== MAIN (the soldier) + costume overlays
GROOT, RIGO, BODY = CH.append_grafter(MAINRIG, C_CH)
GROOT.name = 'Soldier_ROOT'
P = 'mixamorig:'
def recolor_shirt(hexc):
    m = bpy.data.materials['Main_Shirt']
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1)
KHAKI = '#7A6A3E'
recolor_shirt(KHAKI)
def tint_mat(m, hexc, fac):
    N = m.node_tree.nodes; L = m.node_tree.links
    Pn = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if Pn is None: return
    bc = Pn.inputs['Base Color']
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.0 - fac * 0.9
    if bc.links: L.new(bc.links[0].from_socket, hs.inputs['Color'])
    else: hs.inputs['Color'].default_value = bc.default_value
    L.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(hexc), 1); L.new(mx.outputs[2], bc)
tint_mat(bpy.data.materials['Main_Trousers'], '#B7A06A', 0.9)
def cloth_mat(name, hexc, bands=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    Pn.inputs['Base Color'].default_value = (*srgb(hexc), 1); Pn.inputs['Roughness'].default_value = 0.78
    Pn.inputs['Sheen Weight'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs[0])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.0006
    h = nz.outputs['Fac']
    if bands:   # puttees: diagonal wrapped bands
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'; wv.inputs['Scale'].default_value = 18
        L.new(tc.outputs['Object'], wv.inputs[0]); ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'
        L.new(wv.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[1]); h = ad.outputs[0]; bp.inputs['Strength'].default_value = 0.5
    L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], Pn.inputs['Normal'])
    return m
M_SLEEVE = cloth_mat('KhakiSleeve', '#6E5F37'); M_PUTTEE = cloth_mat('Puttee', '#6A5C36', True)
M_BOOT = mat_basic('BootLeather', '#4A2A17', 0.32); M_BOOT.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.4
M_BRASS = mat_basic('Brass', '#C99A3A', 0.25, 1.0)

def dominant_groups(ob, names, thr=0.45):
    idx = {g.index for g in ob.vertex_groups if g.name in names}
    sel = set()
    for v in ob.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx)
        if w >= thr: sel.add(v.index)
    return sel
def overlay(src, name, groups, offset, mat, thr=0.45):
    """copy the faces of src dominated by `groups`, push them out along the normals (rest pose), deform with the same armature."""
    sel = dominant_groups(src, groups, thr)
    me = src.data.copy(); ob = bpy.data.objects.new(name, me); C_CH.objects.link(ob)
    ob.matrix_world = src.matrix_world.copy(); ob.parent = src.parent; ob.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    for vg in src.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    kill = [v for v in bm.verts if v.index not in sel]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free()
    if me.shape_keys:
        ob.shape_key_clear()
    me.materials.clear(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    d = ob.modifiers.new('Push', 'DISPLACE'); d.strength = offset; d.mid_level = 0.0; d.direction = 'NORMAL'
    am = ob.modifiers.new('Armature', 'ARMATURE'); am.object = RIGO
    sm = ob.modifiers.new('Smooth', 'CORRECTIVE_SMOOTH'); sm.factor = 0.5; sm.iterations = 4
    print('OVERLAY', name, len(me.vertices))
    return ob
ARM_G = [P + s + b for s in ('Left', 'Right') for b in ('Arm', 'ForeArm', 'ArmTwist', 'ForeArmTwist')]
SLEEVES = overlay(BODY, 'Main_Sleeves', ARM_G, 0.0065, M_SLEEVE)
SHIN_G = [P + s + 'Leg' for s in ('Left', 'Right')]
PUTTEES = overlay(OB['Main_Trousers'], 'Main_Puttees', SHIN_G, 0.006, M_PUTTEE, 0.6)
FOOT_G = [P + s + b for s in ('Left', 'Right') for b in ('Foot', 'ToeBase')]
BOOTS = overlay(BODY, 'Main_Boots', FOOT_G, 0.014, M_BOOT, 0.3)
OB['Main_Footwear'].hide_render = True; OB['Main_Footwear'].hide_viewport = True
# brass tunic buttons down the shirt front (child of the chest bone)
def child_of(o, rig, bone, f_on=1, keep=True):
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = bone
    setf(f_on); Mh = rig.matrix_world @ rig.pose.bones[bone].matrix
    c.inverse_matrix = Mh.inverted(); return c
# peaked service cap, fitted on the hair at rest, Child Of the head bone
CAPO = OB['cap']
def fit_cap(cap_src, rig, hair, name):
    cap = cap_src.copy(); C_CH.objects.link(cap); cap.name = name
    for i, sl in enumerate(cap.material_slots):
        if sl.material:
            m2 = sl.material.copy(); tint_mat(m2, KHAKI if i == 0 else '#3A2A1A', 0.8); sl.link = 'OBJECT'; sl.material = m2
    setf(1)
    hv = [hair.matrix_world @ v.co for v in hair.data.vertices]
    top = max(p.z for p in hv); cx = sum(p.x for p in hv) / len(hv); cy = sum(p.y for p in hv) / len(hv)
    wid = max(p.y for p in hv) - min(p.y for p in hv)
    s = (wid * 1.38) / max(cap_src.dimensions.x, cap_src.dimensions.y)
    cap.scale = (s, s, s); cap.rotation_euler = (0, 0, rig.matrix_world.to_euler().z + r(cap['visor_rz'] if 'visor_rz' in cap else 0))
    upd(); h = cap.dimensions.z
    cap.location = (cx + 0.012 * math.cos(rig.matrix_world.to_euler().z), cy, top - h * 0.78)
    upd(); child_of(cap, rig, P + 'Head')
    return cap
CAPO['visor_rz'] = 0.0
# ================================================================== OLDER (the hunter): quick landmark rig (rig_char.py)
def append_older(name):
    with bpy.data.libraries.load(OLDRIG, link=False) as (src, dst):
        dst.objects = ['Rig', 'Body']
    rig, body = dst.objects
    rig.name = name + '_rig'; body.name = name + '_body'
    C_CH.objects.link(rig); C_CH.objects.link(body)
    body.parent = rig; body.modifiers['Armature'].object = rig
    for b in rig.pose.bones: b.rotation_mode = 'XYZ'
    return rig, body
def char_copy(rig, body, name, tint=None):
    r2 = rig.copy(); r2.animation_data_clear(); b2 = body.copy(); C_CH.objects.link(r2); C_CH.objects.link(b2)
    b2.parent = r2; b2.modifiers['Armature'].object = r2; r2.name = name + '_rig'; b2.name = name + '_body'
    if tint:
        for sl in b2.material_slots:
            if sl.material:
                m2 = sl.material.copy(); N = m2.node_tree.nodes; L = m2.node_tree.links
                Pn = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = Pn.inputs['Base Color']
                hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = tint
                if bc.links: L.new(bc.links[0].from_socket, hs.inputs['Color'])
                L.new(hs.outputs[0], bc); sl.link = 'OBJECT'; sl.material = m2
    for b in r2.pose.bones: b.rotation_mode = 'XYZ'
    return r2, b2
HUNT, HUNTB = append_older('Hunter')
OBONES = ['hips', 'spine', 'spine1', 'chest', 'neck', 'head', 'clavL', 'clavR', 'upperarmL', 'upperarmR', 'forearmL', 'forearmR',
          'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR']
def OP(**kw):
    d = {b: (0, 0, 0) for b in OBONES}; d.update(kw); return d
def opose(rig, f, Pd, root=None):
    for n, v in Pd.items():
        b = rig.pose.bones[n]; b.rotation_euler = [r(a) for a in v]; b.keyframe_insert('rotation_euler', frame=f)
    if root:
        loc, rz = root
        rig.location = loc; rig.keyframe_insert('location', frame=f)
        rig.rotation_euler = (0, 0, r(rz)); rig.keyframe_insert('rotation_euler', frame=f)
def obj_const(o, path='location'):
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            if fc.data_path in ('location', 'rotation_euler', 'scale'):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ================================================================== bears (WildMesh 3D CC-BY rig, 80 clips), crows, the child
with bpy.data.libraries.load(os.path.join(AS, 'v101lib.blend'), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n not in ('teddy', 'loco', 'pine2', 'fallen', 'ship', 'desk', 'pen', 'rifle', 'fence', 'bench')]
    dst.actions = list(src.actions)
LIBOBS = [o for o in dst.objects if o is not None]
for o in LIBOBS:
    if o.users_collection: continue
    C_FX.objects.link(o)
def relink(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o); return o
ACT = {a.name: a for a in bpy.data.actions}
def tree(root): return [root] + list(root.children_recursive)
BEAR0 = OB['Bear_Animated']
for o in tree(BEAR0):
    o.animation_data_clear()
    if o.type == 'MESH':
        for mat in o.data.materials:
            if mat and not mat.get('blk'):
                bs = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                hsn = next((n for n in mat.node_tree.nodes if n.type == 'HUE_SAT'), None)
                if hsn: hsn.inputs['Value'].default_value = 0.42; hsn.inputs['Saturation'].default_value = 0.75
                if bs: bs.inputs['Roughness'].default_value = 0.6; bs.inputs['Sheen Weight'].default_value = 0.4
                mat['blk'] = 1
        if not any(m.type == 'SUBSURF' for m in o.modifiers) and len(o.data.vertices) > 2000:
            ss = o.modifiers.new('Sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
for _r in ('Bear_Animated', 'Crow0'):
    for o in tree(OB[_r]): o.hide_render = True; o.hide_viewport = True
def dup_tree(root, suffix):
    objs = tree(root); mp = {}
    for o in objs:
        o2 = o.copy(); o2.animation_data_clear(); C_CH.objects.link(o2); o2.name = o.name.split('.')[0] + '_' + suffix; mp[o] = o2
        o2.hide_render = False; o2.hide_viewport = False
    for o, o2 in mp.items():
        if o.parent in mp: o2.parent = mp[o.parent]
        for m in getattr(o2, 'modifiers', []):
            if m.type == 'ARMATURE' and m.object in mp: m.object = mp[m.object]
    return mp[root], list(mp.values())
BEAR_K = [1.0]
def bear(name, scale, loc, rz):
    """scale is relative: 1.0 = an adult black bear 1.65 m long."""
    root, objs = dup_tree(BEAR0, name)
    ctrl = bpy.data.objects.new(name, None); C_CH.objects.link(ctrl); ctrl.empty_display_size = 0.5
    root.parent = ctrl; ctrl.location = V(loc); ctrl.rotation_euler = (0, 0, r(rz)); ctrl.scale = (scale * BEAR_K[0],) * 3
    arm = next(o for o in objs if o.type == 'ARMATURE')
    for o in objs:
        if o.type == 'MESH': o.pass_index = 0
    return ctrl, arm, [o for o in objs if o.type == 'MESH']
_pc, _pa, _pm = bear('Probe', 1.0, (0, 0, -500), 0)
upd(); dg_ = bpy.context.evaluated_depsgraph_get()
_bm = next(o for o in _pm if len(o.data.vertices) > 2000).evaluated_get(dg_)
_xs = [(_bm.matrix_world @ v.co).x for v in _bm.data.vertices]
BEAR_K[0] = 1.65 / (max(_xs) - min(_xs)); print('BEAR_K', BEAR_K[0], max(_xs) - min(_xs))
for _o in [_pc] + list(_pc.children_recursive): bpy.data.objects.remove(_o)
def strip_root(act, bone='RigRoot_01', keep_z=True):
    a2 = act.copy(); a2.name = act.name + '_inplace'
    for fc in list(iter_fcurves(a2)):
        if fc.data_path == f'pose.bones["{bone}"].location' and not (keep_z and fc.array_index == 2):
            fc.mute = True
    return a2
def nla(arm, items):
    ad = arm.animation_data_create(); ad.action = None
    tr = ad.nla_tracks.new()
    for act, s, e in items:
        a0, a1 = act.frame_range; ln = max(1, a1 - a0)
        st = tr.strips.new(act.name[:50], int(s), act)
        st.action_frame_start, st.action_frame_end = a0, max(a0 + 1, a1)
        st.repeat = max(0.05, (e - s) / ln); st.extrapolation = 'HOLD_FORWARD'; st.blend_type = 'REPLACE'
    return tr
def nla_hold(arm, act, s, e, frame):
    """a single frozen pose of `act` at its frame `frame` for [s, e]."""
    ad = arm.animation_data_create(); tr = ad.nla_tracks.new()
    st = tr.strips.new(act.name[:50] + '_h', int(s), act); st.action_frame_start = frame; st.action_frame_end = frame + 1
    st.repeat = max(1.0, e - s); st.extrapolation = 'HOLD_FORWARD'
def walk_speed(ctrl, arm, act):
    ad = arm.animation_data_create(); ad.action = act
    for sl in act.slots: ad.action_slot = sl; break
    a0, a1 = act.frame_range; setf(a0); p0 = (arm.matrix_world @ arm.pose.bones['RigRoot_01'].head).copy()
    setf(a1); p1 = (arm.matrix_world @ arm.pose.bones['RigRoot_01'].head).copy(); ad.action = None
    return (p1 - p0).length / (a1 - a0)
def bone_w(arm, bone, f):
    setf(f); return (arm.matrix_world @ arm.pose.bones[bone].matrix).translation.copy()
def show_tree(objs, ranges):
    for o in objs: show_ranges(o, ranges)

# ================================================================== helpers: stances, FK body, legs, IK hands, face (MAIN)
STANCES = []; WALK = {}
def stance(f, x, y, z, yaw): STANCES.append((f, x, y, z, yaw))
def yawM(yaw): return Matrix.Rotation(r(yaw), 3, 'Z')
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    x, y, z, yaw = s[1:]
    for (f0, f1, p0, p1) in WALK.values():
        if f0 <= f <= f1 and s[0] <= f0:
            t = (f - f0) / float(f1 - f0); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
    return x, y, z, yaw
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
BPOSE = {}; LEGS = {}; FACE = []
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
def legs(f, kind, phase=0.0):
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'crouch': d = 0.40; ul = (78, 78); lg = (-118, -118); ft = (40, 40)
    elif kind == 'kneel': d = 0.52; ul = (88, 10); lg = (-95, -130); ft = (10, 55)
    elif kind == 'walk':
        s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
        ul = (22 * s, -22 * s); lg = (-8 - 34 * max(0, math.cos(phase)), -8 - 34 * max(0, -math.cos(phase))); ft = (4 - 8 * s, 4 + 8 * s)
    LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
def walk_cycle(f0, f1, steps_per_s=2.0):
    n = max(2, int((f1 - f0) / 5))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); ph = math.pi * steps_per_s * (f - f0) / 60.0
        legs(f, 'walk', ph)
IKT = add_ik(RIGO, C_CH)
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    Xv = Y.cross(Z); return Matrix((Xv, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(f, -0.35, sg * 0.75, 0.85)
    if kind == 'out': return W(f, 0.1, sg * 1.0, 1.2)
    if kind == 'front': return W(f, 0.6, sg * 0.6, 1.0)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    """relaxed hanging arm (IK on): hand beside the thigh, palm in, slight elbow bend."""
    sg = -1 if side == 'R' else 1
    hand(side, f, W(f, 0.04, sg * 0.25, 0.86), WD(f, (0.15, 0, -1)), WD(f, (0, -sg, 0)), 1.0, 'low')
CH.EXPR.update({
    'curious': {'brows_up': 0.55, 'eyes_wide': 0.25, 'smile_L': 0.2}, 'soft_smile': {'happy': 0.55, 'brows_up': 0.35},
    'grin': {'happy': 1.2, 'brows_up': 0.7, 'smile': 0.4}, 'laugh': {'happy': 1.35, 'smile': 0.5, 'vis_A': 0.35, 'brows_up': 0.5},
    'say_win': {'happy': 0.6, 'vis_E': 0.55}, 'say_nie': {'happy': 0.7, 'vis_E': 0.3, 'vis_A': 0.2},
    'proud_s': {'happy': 0.8, 'brows_up': 0.3}, 'resolve': {'stubborn': 0.6, 'brows_down': 0.35},
    'worry': {'brows_sad': 0.75, 'sad': 0.35}, 'sad_peak': {'sad': 1.3, 'brows_sad': 1.0, 'frown': 0.45},
    'brave': {'sad': 0.3, 'happy': 0.35, 'brows_sad': 0.4}, 'wistful': {'happy': 0.35, 'brows_sad': 0.5},
    'delight': {'happy': 1.0, 'eyes_wide': 0.35, 'brows_up': 0.6}, 'tender': {'happy': 0.7, 'brows_sad': 0.25},
    'surprise_s': {'surprised': 0.9, 'eyes_wide': 0.6, 'brows_up': 0.6}, 'focus': {'brows_down': 0.55, 'vis_M': 0.25},
    'swallow': {'sad': 0.25, 'vis_M': 0.5, 'brows_sad': 0.3}})
def fb(f, name, ramp=8): FACE.append((f, name, ramp))

# ================================================================== world positions used by several beats
x1, x2, x3, x4, x5, x6, x7 = (X[k] for k in range(1, 8))
LOGP = V(sc['LOGP'])
SALE = sc['SALE_CRATE']; CRATE_C = V(SALE[:3]); CRATE_TOP = 0.0
SC_ = OB['SaleCrate']; upd()
CRATE_TOP = max((SC_.matrix_world @ V(c)).z for c in SC_.bound_box)

# ================================================================== B1–B3a  S1 forest: the hunter, the rifle, the mother, the cub
H1 = V((x1, 0.0, 0.0))
RIFLE_UP = OP(upperarmR=(62, 10, 0), forearmR=(75, 0, 0), upperarmL=(78, -12, 0), forearmL=(18, 0, 0), head=(12, 0, 0), chest=(-4, 0, 0), spine1=(0, 8, 0))
RIFLE_KICK = OP(upperarmR=(60, 10, 0), forearmR=(75, 0, 0), upperarmL=(74, -12, 0), forearmL=(18, 0, 0), head=(4, 0, 0), chest=(-10, 0, 0), spine1=(-4, 8, 0))
RIFLE_LOW = OP(upperarmR=(28, 4, -6), forearmR=(52, 0, 0), upperarmL=(34, -6, 6), forearmL=(54, 0, 0), head=(18, 0, 0), chest=(4, 0, 0), spine1=(4, 4, 0))
STANDH = OP(upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(12, 0, 0), forearmR=(12, 0, 0))
CARRY = OP(upperarmR=(36, -6, -10), forearmR=(88, 0, 0), upperarmL=(36, 6, 10), forearmL=(88, 0, 0), head=(14, 0, 0), chest=(2, 0, 0), spine1=(-4, 0, 0))
KNEELH = OP(spine=(10, 0, 0), spine1=(18, 0, 0), chest=(10, 0, 0), neck=(2, 0, 0), head=(4, 0, 0),
            upperarmL=(14, 0, -5), forearmL=(24, 0, 0), upperarmR=(14, 0, 5), forearmR=(24, 0, 0))   # NATURAL POSTURE: he stands and bends at the hips (no kneel)
KNEELC = dict(KNEELH)
SQZ = 0.0
HIPZ = HUNT.data.bones['hips'].head_local.z
opose(HUNT, 1, RIFLE_UP, root=(H1, 180)); opose(HUNT, 8, RIFLE_UP); opose(HUNT, 10, RIFLE_KICK); opose(HUNT, 14, RIFLE_KICK); opose(HUNT, 22, RIFLE_UP)   # recoil right after the flash (f8)
opose(HUNT, 34, RIFLE_LOW); opose(HUNT, 60, RIFLE_LOW); opose(HUNT, 110, RIFLE_LOW); opose(HUNT, 240, RIFLE_LOW)
# B3a: kneeling in front of the log, facing the camera side (rz 0 = faces -Y... rig faces -Y; 180 = faces +Y)
HK = V((x1 + 0.7, 7.3, 0.0))
opose(HUNT, 241, KNEELC, root=(HK - V((0, 0, SQZ)), 180 + 160))
opose(HUNT, 300, KNEELC); opose(HUNT, 330, KNEELC, root=(HK - V((0, 0, SQZ)), 340))
opose(HUNT, 352, STANDH, root=(HK, 340)); opose(HUNT, 366, STANDH, root=(HK, 270))
for i, f in enumerate(range(366, 415, 8)):
    ph = (f - 366) / 60.0 * math.pi * 1.8; s_ = math.sin(ph)
    pz = OP(thighL=(20 * s_, 0, 0), thighR=(-20 * s_, 0, 0), shinL=(-10 - 25 * max(0, math.cos(ph)), 0, 0), shinR=(-10 - 25 * max(0, -math.cos(ph)), 0, 0),
            upperarmL=(-12 * s_, 0, -4), upperarmR=(12 * s_, 0, 4), forearmL=(15, 0, 0), forearmR=(15, 0, 0), head=(6, 0, 0))
    opose(HUNT, f, pz, root=(HK + V((-(f - 366) * 0.018, 0, 0)), 270))
obj_const(HUNT)
for fc in iter_fcurves(HUNT.animation_data.action):
    if fc.data_path in ('location', 'rotation_euler'):
        for k in fc.keyframe_points:
            if 330 <= k.co.x < 414: k.interpolation = 'LINEAR'
# head acting on the guilty close-up (no face keys on this rig): looks down at the cub, a slow shake, a sigh, eyes up
_hb = HUNT.pose.bones['head']; _nb = HUNT.pose.bones['neck']
for f, hv, nv in ((241, (6, 0, 0), (0, 0, 0)), (256, (12, 8, -5), (2, 0, 0)), (269, (14, -9, 7), (3, 0, 0)), (282, (8, 11, -4), (2, 0, 0)),
                  (296, (15, -7, 4), (3, 0, 0)), (312, (2, 4, 0), (0, 0, 0)), (330, (6, 0, 0), (0, 0, 0))):
    _hb.rotation_euler = [r(a) for a in hv]; _hb.keyframe_insert('rotation_euler', frame=f)
    _nb.rotation_euler = [r(a) for a in nv]; _nb.keyframe_insert('rotation_euler', frame=f)
RIFLE = relink(OB['rifle'], C_CH); RIFLE.parent = None
setf(1); upd()
rd = RIFLE.dimensions; RIFLE.scale = (1.1 / max(rd),) * 3 if max(rd) > 0 else (1, 1, 1)
# the rifle follows the right hand bone (Child Of, set at f1 from the v101 calibrated pose)
RIFLE.location = H1 + V((0.13, 0.42, 1.36)); RIFLE.rotation_euler = (0, 0, r(180)); upd()
child_of(RIFLE, HUNT, 'handR', 1)
show_ranges(RIFLE, [(1, 240)])
# mother: lying still in the open snow just past the END of the log (director: the hook must land on a readable bear; behind the log she read as a lump)
DM = V((0.9, 0.0, 0.0))
MOTH, MOTH_ARM, MOTH_M = bear('Mother', 0.95, LOGP + V((1.9, 0.8, 0.0)) + DM, 100)
nla_hold(MOTH_ARM, ACT['Lying_Idle_01'], 1, 420, 1)
show_tree([MOTH] + MOTH_M, [(1, 414)])
# cub in the forest: hidden behind the mother, pops up on "cub" (f185-191), looks around
CUBF, CUBF_ARM, CUBF_M = bear('CubF', 0.32, LOGP + V((1.7, 1.55, -0.45)) + DM, 250)   # stays hidden behind the mother until it pops up
nla(CUBF_ARM, [(ACT['Sitting_Idle_01'], 1, 340), (strip_root(ACT['Walk']), 340, 420)])
# the cub sits beside its mother all through B2 (a rise out of the snow read as a clip)
for f, z, rz in ((1, 0.0, 250), (180, 0.0, 250), (186, 0.0, 255), (191, 0.0, 255), (205, 0.0, 230), (222, 0.0, 280), (240, 0.0, 262), (330, 0.0, 262)):
    CUBF.location.z = z; CUBF.rotation_euler = (0, 0, r(rz)); CUBF.keyframe_insert('location', frame=f); CUBF.keyframe_insert('rotation_euler', frame=f)
show_tree([CUBF] + CUBF_M, [(1, 414)])   # in place beside the mother from the first frame (no pop-in)
_cw = 0.0
# cub follows the hunter (f340-414)
_c0 = CUBF.location.copy()
CUBF.keyframe_insert('location', frame=338)
CUBF.location = V((LOGP.x + 1.8, LOGP.y + 1.3, 0.0)); CUBF.keyframe_insert('location', frame=344)   # round the mother's end
CUBF.location = V((LOGP.x + 1.8, LOGP.y - 0.5, 0.0)); CUBF.keyframe_insert('location', frame=356)   # through the gap between the log's end and the mother (no clip)
CUBF.location = V((HK.x + 0.9, HK.y - 0.45, 0.0)); CUBF.rotation_euler = (0, 0, r(185)); CUBF.keyframe_insert('location', frame=372); CUBF.keyframe_insert('rotation_euler', frame=345)
CUBF.location = V((HK.x - 0.1, HK.y - 0.5, 0.0)); CUBF.keyframe_insert('location', frame=414)
# cub in the coat: dropped (re-staged)
CUBC, CUBC_ARM, CUBC_M = bear('CubC', 0.32, (0, 0, 0), 0)
nla(CUBC_ARM, [(ACT['StandHind_Idle_01'], 1, 600)])
CUBC.parent = HUNT; CUBC.parent_type = 'BONE'; CUBC.parent_bone = 'chest'
CUBC.location = (0.0, 0.0, 0.0); CUBC.rotation_euler = (r(-90), 0, r(180)); upd()
show_tree([CUBC] + CUBC_M, [(FEND + 5, FEND + 6)])
# crows burst from the pines at the crack (f8)
CROW_SRC = OB['Crow0']
crows = []
for i in range(9):
    ctrl, objs = dup_tree(CROW_SRC, f'c{i}')
    for o in objs:
        if o.animation_data and o.animation_data.action and o is not ctrl:
            for fc in iter_fcurves(o.animation_data.action):
                if not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
    ctrl.animation_data_clear()
    sx, sy, sz = x1 + rnd.uniform(-1.5, 3.5), rnd.uniform(3.5, 8), rnd.uniform(2.6, 4.5)
    ctrl.scale = (0.02,) * 3
    ctrl.location = (sx, sy, sz); ctrl.keyframe_insert('location', frame=9)
    ctrl.location = (sx + rnd.uniform(2, 7), sy + rnd.uniform(2, 6), sz + rnd.uniform(5, 9)); ctrl.keyframe_insert('location', frame=90)
    ctrl.rotation_euler = (0, 0, r(rnd.uniform(-30, 60))); ctrl.keyframe_insert('rotation_euler', frame=9)
    show_tree(objs, [(9, 94)]); crows.append(ctrl)
# snow clump falling off a branch above the hunter (f10-60): a few soft white chunks
M_SNOWC = mat_basic('SnowClump', '#F4F8FF', 0.6)
for i in range(0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.05 + 0.03 * rnd.random())
    for v in bm.verts: v.co += v.normal * rnd.uniform(-0.012, 0.012)
    me = bpy.data.meshes.new('Clump'); bm.to_mesh(me); bm.free(); me.materials.append(M_SNOWC)
    o = bpy.data.objects.new(f'SnowClump{i}', me); C_FX.objects.link(o)
    p0 = H1 + V((rnd.uniform(-0.6, 0.4), rnd.uniform(0.6, 1.4), 2.9 + rnd.uniform(0, 0.3)))
    for f, p in ((9, p0), (12, p0), (45, V((p0.x + rnd.uniform(-0.2, 0.2), p0.y, 0.05)))):
        o.location = p; o.keyframe_insert('location', frame=f)
    show_ranges(o, [(9, 94)])
# a snow-laden branch that sheds it (the trigger), visible above in the hook
# steam plume on the horizon -> steam wipe (f380-414) and its reverse on the platform (f415-430)
M_STEAM = bpy.data.materials.new('Steam'); M_STEAM.use_nodes = True
Ns = M_STEAM.node_tree.nodes; Ls = M_STEAM.node_tree.links
for n in list(Ns):
    if n.type == 'BSDF_PRINCIPLED': Ns.remove(n)
em = Ns.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#F6F8FA'), 1); em.inputs['Strength'].default_value = 2.2
tr_ = Ns.new('ShaderNodeBsdfTransparent'); mxs = Ns.new('ShaderNodeMixShader')
tcs = Ns.new('ShaderNodeTexCoord'); nzs = Ns.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 2.2; nzs.inputs['Detail'].default_value = 5
Ls.new(tcs.outputs['Generated'], nzs.inputs[0])
grd = Ns.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'; mpg = Ns.new('ShaderNodeMapping'); mpg.inputs['Location'].default_value = (-0.5, -0.5, 0)
mpg.inputs['Scale'].default_value = (2, 2, 2); Ls.new(tcs.outputs['Generated'], mpg.inputs[0]); Ls.new(mpg.outputs[0], grd.inputs[0])
mul = Ns.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Ls.new(nzs.outputs['Fac'], mul.inputs[0]); Ls.new(grd.outputs['Fac'], mul.inputs[1])
cov = Ns.new('ShaderNodeValue'); cov.name = 'Cover'; cov.outputs[0].default_value = 0.0
add = Ns.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True
mul2 = Ns.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Ls.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 2.6
Ls.new(mul2.outputs[0], add.inputs[0]); Ls.new(cov.outputs[0], add.inputs[1])
mul3 = Ns.new('ShaderNodeMath'); mul3.operation = 'MULTIPLY'; mul3.use_clamp = True; Ls.new(add.outputs[0], mul3.inputs[0]); Ls.new(cov.outputs[0], mul3.inputs[1])
mul3.inputs[1].default_value = 1.0
Ls.new(mul3.outputs[0], mxs.inputs[0]); Ls.new(tr_.outputs[0], mxs.inputs[1]); Ls.new(em.outputs[0], mxs.inputs[2])
Ls.new(mxs.outputs[0], Ns['Material Output'].inputs[0])
M_STEAM.blend_method = 'BLEND' if hasattr(M_STEAM, 'blend_method') else None
def wipe(name, frames):
    """frames: [(f, cover 0..1)]: a soft steam card fixed in front of the lens (parented to the camera later)."""
    m = M_STEAM.copy(); m.name = 'Steam_' + name
    o = plane_obj(name, 1.2, 2.2, m)
    v = m.node_tree.nodes['Cover'].outputs[0]
    for f, cv in frames:
        v.default_value = cv; v.keyframe_insert('default_value', frame=f)
    return o
def plane_obj(name, sx, sy, m, c=None):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co.x *= sx; v.co.y *= sy
    me.uv_layers.new()
    for l in me.loops: me.uv_layers[0].data[l.index].uv = (me.vertices[l.vertex_index].co.x / sx + 0.5, me.vertices[l.vertex_index].co.y / sy + 0.5)
    o = bpy.data.objects.new(name, me); (c or C_FX).objects.link(o); me.materials.append(m); return o
WIPES = []
# distant locomotive plume rising over the pines (S1, f380-414)
PLUME = []
for i in range(6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    me = bpy.data.meshes.new('Plume'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    mm = mat_basic('PlumeM', '#F2F4F6', 0.9); me.materials.append(mm)
    o = bpy.data.objects.new(f'Plume{i}', me); C_FX.objects.link(o)
    base = V((x1 - 28 + i * 2.2, 55, 9 + i * 1.6))
    for f, s in ((370, 0.3), (414, 3.0 + i * 0.4)):
        o.location = base + V((0, 0, (f - 370) * 0.05)); o.scale = (s, s, s * 0.8)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    show_ranges(o, [(360, 414)]); PLUME.append(o)

# ================================================================== B3b–B5  S2 platform: the soldier spots the cub, pays, gets licked, names her
H2 = V((x2 + 0.05, -0.55, 0.0))
opose(HUNT, 415, STANDH, root=(H2, 90)); opose(HUNT, 470, STANDH); opose(HUNT, 525, STANDH)
OPEN_H = OP(upperarmL=(8, 0, -4), upperarmR=(14, 0, 6), forearmL=(18, 0, 0), forearmR=(30, 0, 0), head=(10, 0, 0))
PALM_H = OP(upperarmL=(8, 0, -4), forearmL=(18, 0, 0), upperarmR=(40, 0, 4), forearmR=(62, 0, 0), handR=(0, 80, 0), head=(14, 0, 0), spine1=(4, 0, 0))
opose(HUNT, 526, OPEN_H, root=(H2, 90)); opose(HUNT, 560, PALM_H); opose(HUNT, 590, PALM_H); opose(HUNT, 610, OPEN_H); opose(HUNT, 641, OPEN_H)
opose(HUNT, 642, OPEN_H, root=(V((x2 - 30, 40, -20)), 90))          # off set after B4
# the cub on the sale crate (B4-B5): sits, then stands up to lick his cheek
CUBP, CUBP_ARM, CUBP_M = bear('CubP', 0.32, (CRATE_C.x - 0.18, CRATE_C.y, CRATE_TOP), 0)
nla(CUBP_ARM, [(ACT['Sitting_Idle_01'], 415, 646), (ACT['Trans_Sitting_to_StandHind'], 646, 662), (ACT['StandHind_Idle_01'], 662, 760)])
show_tree([CUBP] + CUBP_M, [(415, 743)])
# MAIN on the platform
MS = V((x2 + 1.75, -1.0, 0.0))
stance(1, x2 + 40, 60, -30, 0)                       # off set during S1
stance(415, MS.x, MS.y, 0.0, 200)
stance(526, CRATE_C.x + 0.92, CRATE_C.y + 0.12, 0.0, 180)
stance(642, CRATE_C.x + 0.78, CRATE_C.y + 0.02, 0.0, 180)
legs(1, 'stand'); legs(415, 'stand'); legs(526, 'stand'); legs(540, 'crouch'); legs(590, 'crouch'); legs(612, 'stand'); legs(642, 'stand'); legs(652, 'crouch'); legs(743, 'crouch')
body(415, 2, 4, -55, 0, -20); body(436, 2, 2, -48, 0, -18); body(448, 2, 0, 0, 2, 0); body(463, 3, 2, 8, 6, 0); body(490, 2, 0, 4, -3, 0); body(525, 3, 4, 2, 0, 0)
body(526, 8, 18, 0, 0, 0); body(545, 22, 24, -4, 0, 0); body(560, 24, 26, -4, 0, 0); body(590, 14, 10, 0, 0, 0); body(615, 2, -2, 0, 3, 0); body(641, 2, 0, 4, 0, 0)
body(642, 10, 6, 0, 0, 0); body(660, 12, 4, 14, 10, 0); body(672, 6, -6, 22, 14, 0); body(690, 8, 2, 8, 4, 0); body(710, 8, 6, -6, 0, 0); body(743, 10, 4, 0, 0, 0)
fb(415, 'neutral'); fb(440, 'curious', 8); fb(455, 'surprise_s', 6); fb(470, 'soft_smile', 8); fb(500, 'curious', 8)
fb(526, 'focus', 8); fb(575, 'soft_smile', 8); fb(605, 'grin', 6); fb(628, 'proud_s', 8)
fb(642, 'soft_smile', 6); fb(656, 'surprise_s', 6); fb(668, 'laugh', 6); fb(688, 'say_win', 4); fb(699, 'say_nie', 4); fb(712, 'grin', 6); fb(730, 'proud_s', 8)
rest('R', 415); rest('L', 415); grip(RIGO, 1, 'R', 'relaxed'); grip(RIGO, 1, 'L', 'relaxed')
# B4: the $20 note lies on the crate lid; his flat right hand presses it toward the hunter, then lifts off (fallback staging, no hand-over)
NOTE_P = V((CRATE_C.x + 0.27, CRATE_C.y + 0.14, CRATE_TOP + 0.002))
rest('R', 526); rest('L', 526)
hand('R', 540, NOTE_P + V((0.0, 0.0, 0.11)), WD(540, (1, 0.1, -0.2)), WD(540, (0, 0, -1)), 1.0, 'out')
hand('R', 552, NOTE_P + V((0.02, 0.0, 0.035)), WD(552, (1, 0.1, -0.05)), WD(552, (0, 0, -1)), 1.0, 'out')
hand('R', 572, NOTE_P + V((-0.03, 0.0, 0.035)), WD(572, (1, 0.1, -0.05)), WD(572, (0, 0, -1)), 1.0, 'out')
hand('R', 590, NOTE_P + V((0.0, 0.0, 0.16)), WD(590, (1, 0, -0.3)), WD(590, (0, 0, -1)), 1.0, 'out')
for f in (540, 590):   # NATURAL POSTURE: crouched, the free left hand rests on his knee (a standing rest target folded the arm up)
    hand('L', f, W(f, 0.42, 0.16, 0.56), WD(f, (1, 0, -0.5)), WD(f, (0, 0, -1)), 1.0, 'out')
rest('R', 610); rest('L', 612); rest('L', 641)
grip(RIGO, 526, 'R', 'relaxed'); grip(RIGO, 540, 'R', 'flat'); grip(RIGO, 590, 'R', 'flat'); grip(RIGO, 606, 'R', 'relaxed')
# B5: crouched, hands resting on his knees (no contact with the cub)
for f in (652, 743):
    hand('R', f, W(f, 0.42, -0.16, 0.56), WD(f, (1, 0, -0.5)), WD(f, (0, 0, -1)), 1.0, 'out')
    hand('L', f, W(f, 0.42, 0.16, 0.56), WD(f, (1, 0, -0.5)), WD(f, (0, 0, -1)), 1.0, 'out')
rest('R', 642); rest('L', 642)
grip(RIGO, 652, 'R', 'cup'); grip(RIGO, 652, 'L', 'cup')
# the $20 note + collar + tag
M_NOTE = bpy.data.materials.new('Note'); M_NOTE.use_nodes = True
Nn = M_NOTE.node_tree.nodes; Ln = M_NOTE.node_tree.links; Pn = Nn['Principled BSDF']
wvn = Nn.new('ShaderNodeTexWave'); wvn.inputs['Scale'].default_value = 40; wvn.inputs['Distortion'].default_value = 3
rmp = Nn.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (*srgb('#5E7A5A'), 1); rmp.color_ramp.elements[1].color = (*srgb('#C9D3B5'), 1)
Ln.new(wvn.outputs['Fac'], rmp.inputs[0]); Ln.new(rmp.outputs[0], Pn.inputs['Base Color']); Pn.inputs['Roughness'].default_value = 0.7
NOTE = plane_obj('Note20', 0.155, 0.068, M_NOTE, C_FX); NOTE.location = NOTE_P; NOTE.rotation_euler = (0, 0, r(85))
show_ranges(NOTE, [(526, 641)])
M_COLLAR = mat_basic('Collar', '#5B3A22', 0.55)
def collar_for(arm, name, s):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.62, radius2=0.62, depth=0.16)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_COLLAR)
    o = bpy.data.objects.new(name, me); C_CH.objects.link(o)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.05
    # tag: brass disc with WINNIE on its front face
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.2, radius2=0.2, depth=0.03)
    me2 = bpy.data.meshes.new(name + 'Tag'); bm.to_mesh(me2); bm.free(); me2.materials.append(M_BRASS)
    tag = bpy.data.objects.new(name + '_Tag', me2); C_CH.objects.link(tag)
    return o, tag
def attach_neck(o, arm, s, off=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'RigNeck2_020'
    o.location = V(off); o.rotation_euler = [r(a) for a in rot]; o.scale = (s, s, s)

# ================================================================== B6  S3 camp road: the mascot parade
WALK_V = 1.25 / 60.0
stance(744, x3 - 0.6, -14.0, 0.0, 90)
WALK['b6'] = (744, 894, (x3 - 0.6, -14.0), (x3 - 0.6, -14.0 + WALK_V * 150))
walk_cycle(744, 894, 2.0)
body(744, 2, -4, 0, 0, 0); body(790, 2, -6, -4, 0, 0); body(800, 4, 14, -18, -4, 0); body(815, 3, 8, -10, 0, 0); body(840, 2, -4, 0, 0, 0); body(894, 2, -4, 0, 0, 0)
fb(744, 'proud_s', 6); fb(770, 'grin', 6); fb(800, 'tender', 6); fb(812, 'laugh', 6); fb(830, 'proud_s', 8)
# left arm swings, right fist holds the leash loop low at the hip
for f in range(744, 895, 15):
    ph = math.pi * 2.0 * (f - 744) / 60.0
    hand('L', f, W(f, 0.06 + 0.07 * math.sin(ph), 0.25, 0.87), WD(f, (0.12 + 0.15 * math.sin(ph), 0, -1)), WD(f, (0, -1, 0)), 1.0, 'low')
    hand('R', f, W(f, 0.12, -0.25, 0.93), WD(f, (0.4, 0, -0.9)), WD(f, (0, 1, 0)), 1.0, 'low')
grip(RIGO, 744, 'R', 'fist'); grip(RIGO, 744, 'L', 'relaxed')
WINY, WINY_ARM, WINY_M = bear('WinnieY', 0.42, (0, 0, 0), 90)
v_trot = walk_speed(WINY, WINY_ARM, ACT['Walk'])
print('WINY_WALK_SPEED', v_trot)
wy_act = strip_root(ACT['Walk'])
nla(WINY_ARM, [(wy_act, 744, 894), (ACT['Sitting_Idle_01'], 895, 1170)])
for f in (744, 894):
    WINY.location = W(f, -0.2, -0.75, 0.0); WINY.keyframe_insert('location', frame=f)
WINY.rotation_euler = (0, 0, r(90)); WINY.keyframe_insert('rotation_euler', frame=744)
# marching rank behind him (legs/backs only): copies of MAIN's rig and meshes in uniform
MAIN_MESHES = [o for o in OB if o.parent == RIGO and o.type == 'MESH']
def main_copy(name):
    rg = RIGO.copy(); rg.animation_data_clear(); C_CH.objects.link(rg); rg.name = name + '_Rig'; rg.parent = None
    for pb in rg.pose.bones:
        for cn in list(pb.constraints):
            if cn.type in ('IK',) or (getattr(cn, 'target', None) not in (None, RIGO)): pb.constraints.remove(cn)
            elif getattr(cn, 'target', None) is RIGO: cn.target = rg
    ms = []
    for o in MAIN_MESHES:
        if o.hide_render or o.name == 'Main_Footwear': continue
        o2 = o.copy(); C_CH.objects.link(o2); o2.parent = rg; o2.name = name + '_' + o.name
        for m in o2.modifiers:
            if m.type == 'ARMATURE': m.object = rg
        ms.append(o2)
    return rg, ms
RANK = []
for i, (lx, ly) in enumerate(((-2.2, -0.5), (-2.2, 0.5), (-3.6, -0.5), (-3.6, 0.5))):
    rg, ms = main_copy(f'Rank{i}')
    RANK.append((rg, ms, lx, ly))
    for f in range(744, 895, 5):
        ph = math.pi * 2.0 * (f - 744) / 60.0 + (math.pi if i % 2 else 0)
        s_ = math.sin(ph)
        pz = {'LeftUpLeg': (22 * s_, 0, 0), 'RightUpLeg': (-22 * s_, 0, 0), 'LeftLeg': (-8 - 34 * max(0, math.cos(ph)), 0, 0),
              'RightLeg': (-8 - 34 * max(0, -math.cos(ph)), 0, 0), 'LeftArm': (0, 0, 0), 'RightArm': (0, 0, 0)}
        key_pose(rg, f, pz)
        p = W(f, lx, ly, 0.0); rg.location = p; rg.rotation_euler = (0, 0, r(90)); rg.keyframe_insert('location', frame=f); rg.keyframe_insert('rotation_euler', frame=f)
    show_tree([rg] + ms, [(831, 894)])

# ================================================================== B7–B8  S4 dock: overseas; Winnie can't go
GANG = V(sc['GANG']); BOLL = V(sc['BOLLARD'])
for _n in ('DockLamp0', 'DockLamp1', 'DockLamp2'): OB[_n].hide_render = True   # director audit: their globes read as floating dots by MAIN's head
stance(895, GANG.x + 1.6, -3.2, 0.0, -90)
stance(1048, BOLL.x + 0.05, BOLL.y + 0.92, 0.0, -90)
stance(1100, BOLL.x + 0.05, BOLL.y + 0.92, 0.0, -90)
legs(895, 'stand'); legs(1047, 'stand'); legs(1048, 'crouch'); legs(1098, 'crouch'); legs(1118, 'stand'); legs(1149, 'stand')
body(895, 0, -18, 6, 0, 0); body(940, 0, -26, 0, 0, 0); body(990, 0, -14, -6, 0, 0); body(1005, 0, -24, 0, 0, 0); body(1020, 2, 18, 20, 3, 0); body(1047, 4, 24, 26, 5, 0)
body(1048, 10, 8, 30, 4, 0); body(1067, 12, 14, 34, 8, 0); body(1090, 10, 8, 26, 3, 0); body(1118, 2, 0, 10, 0, 0); body(1135, 2, -6, -60, 0, -25); body(1149, 2, -4, -70, 0, -30)
fb(895, 'neutral'); fb(960, 'resolve', 8); fb(1000, 'swallow', 6); fb(1012, 'resolve', 6); fb(1030, 'worry', 8)
fb(1048, 'worry', 6); fb(1062, 'sad_peak', 6); fb(1090, 'brave', 8); fb(1110, 'wistful', 8); fb(1130, 'resolve', 8)
for f in (895, 1047):
    hand('R', f, W(f, 0.15, -0.26, 0.9), WD(f, (0.4, 0, -0.9)), WD(f, (0, -1, 0)), 1.0, 'low')
rest('L', 895); rest('L', 1047); grip(RIGO, 895, 'L', 'relaxed')
# B8: the leash is already looped on the bollard; his right fist on the leash opens on "couldn't" (f1067); left hand on his knee
BTOP = BOLL + V((0, 0, 0.6))
hand('R', 1048, BTOP + V((0.0, 0.2, 0.03)), WD(1048, (1, 0, -0.3)), WD(1048, (0, -1, 0)), 1.0, 'out')
hand('R', 1067, BTOP + V((0.0, 0.2, 0.03)), WD(1067, (1, 0, -0.3)), WD(1067, (0, -1, 0)), 1.0, 'out')
hand('R', 1080, BTOP + V((0.0, 0.26, 0.15)), WD(1080, (1, 0, 0)), WD(1080, (0, 0, -1)), 1.0, 'out')
hand('R', 1098, W(1098, 0.42, -0.16, 0.56), WD(1098, (1, 0, -0.5)), WD(1098, (0, 0, -1)), 1.0, 'out')
rest('R', 1118); rest('R', 1149)
hand('L', 1048, W(1048, 0.42, 0.16, 0.56), WD(1048, (1, 0, -0.5)), WD(1048, (0, 0, -1)), 1.0, 'out')
hand('L', 1098, W(1098, 0.42, 0.16, 0.56), WD(1098, (1, 0, -0.5)), WD(1098, (0, 0, -1)), 1.0, 'out')
rest('L', 1118); rest('L', 1149)
grip(RIGO, 1048, 'R', 'fist'); grip(RIGO, 1064, 'R', 'fist'); grip(RIGO, 1072, 'R', 'relaxed'); grip(RIGO, 1048, 'L', 'cup')
# Winnie beside him at the gangway (B7) then sitting by the bollard, head tilt + paw lift (B8)
for f, p, rz in ((895, W(895, 0.25, -0.75, 0.0), -60), (1047, W(1047, 0.25, -0.75, 0.0), -60), (1048, BOLL + V((-0.55, 0.25, 0)), 20), (1149, BOLL + V((-0.55, 0.25, 0)), 20)):
    WINY.location = p; WINY.rotation_euler = (0, 0, r(rz)); WINY.keyframe_insert('location', frame=f); WINY.keyframe_insert('rotation_euler', frame=f)
obj_const(WINY)
for fc in iter_fcurves(WINY.animation_data.action):
    for k in fc.keyframe_points:
        if 744 <= k.co.x < 894: k.interpolation = 'LINEAR'
show_tree([WINY] + WINY_M, [(744, 1149)])
# soldiers boarding (backs only) on the gangway
GW_DIR = V((0, -math.cos(r(24)), math.sin(r(24))))
for i in range(3):
    rg, ms = main_copy(f'Board{i}')
    s0 = 0.6 + i * 1.6
    for f in range(895, 1048, 5):
        sdist = s0 + (f - 895) * 0.012
        p = V((GANG.x + (0.2 if i % 2 else -0.2), GANG.y, GANG.z)) + GW_DIR * sdist + V((0, 0, 0.06))
        ph = math.pi * 1.6 * (f - 895) / 60.0 + i
        s_ = math.sin(ph)
        key_pose(rg, f, {'LeftUpLeg': (30 + 18 * s_, 0, 0), 'RightUpLeg': (30 - 18 * s_, 0, 0), 'LeftLeg': (-30 - 20 * max(0, math.cos(ph)), 0, 0),
                         'RightLeg': (-30 - 20 * max(0, -math.cos(ph)), 0, 0), 'Spine': (8, 0, 0)})
        rg.location = p; rg.rotation_euler = (0, 0, r(-90)); rg.keyframe_insert('location', frame=f); rg.keyframe_insert('rotation_euler', frame=f)
    show_tree([rg] + ms, [(895, 1047)])
# leash: a curve from his right hand to Winnie's collar (B6-B7), then from the bollard to the collar (B8)
def leash(name, a_obj, b_obj, ranges):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
    o = bpy.data.objects.new(name, cu); C_CH.objects.link(o); cu.materials.append(M_COLLAR)
    for i, tgt in enumerate((a_obj, b_obj)):
        bp_ = sp.bezier_points[i]; bp_.co = (0, 0, 0); bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
        hk = o.modifiers.new(f'Hook{i}', 'HOOK'); hk.object = tgt
        hk.vertex_indices_set([i * 3, i * 3 + 1, i * 3 + 2])
    show_ranges(o, ranges); return o
def anchor_bone(name, rig, bone, off):
    e = bpy.data.objects.new(name, None); C_CH.objects.link(e); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone; e.location = V(off)
    return e
HAND_A = anchor_bone('LeashHand', RIGO, P + 'RightHand', (0.0, 0.08, 0.03))
COL_Y = anchor_bone('LeashCollarY', WINY_ARM, 'RigNeck2_020', (0.0, 0.0, -0.3))
BOLL_A = bpy.data.objects.new('LeashBollard', None); C_CH.objects.link(BOLL_A); BOLL_A.location = BOLL + V((0, 0, 0.5))
leash('LeashA', HAND_A, COL_Y, [(744, 1047)]); leash('LeashB', BOLL_A, COL_Y, [(1048, 1149)])
# logo stencil on the dock crate (+Y face, white paint), readable f900-1015
LC = OB['LogoCrate']; lcd = LC.dimensions
M_LOGO = bpy.data.materials.new('LogoStencil'); M_LOGO.use_nodes = True
Nl = M_LOGO.node_tree.nodes; Ll = M_LOGO.node_tree.links; Pl = Nl['Principled BSDF']
li = Nl.new('ShaderNodeTexImage'); li.image = bpy.data.images.load('/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png'); li.extension = 'CLIP'
Ll.new(li.outputs['Color'], Pl.inputs['Base Color']); Ll.new(li.outputs['Alpha'], Pl.inputs['Alpha']); Pl.inputs['Roughness'].default_value = 0.6
iw, ih = li.image.size
LOGO = plane_obj('LogoStencil', 0.82, 0.82 * ih / iw, M_LOGO, C_FX); LOGO.hide_render = True   # client rule Dec 28: no 'DA KRAS FILMS' title, ever (plain crate)
upd()
_c = LC.matrix_world.translation.copy(); _dir = LC.matrix_world.to_3x3() @ V((0, 1, 0)); _dir.z = 0; _dir.normalize()   # flat on the crate's real +Y face (no billboard)
_half = lcd.y * 0.5
_zc = _c.z if _c.z > 0.3 else lcd.z * 0.5
LOGO.location = V((_c.x, _c.y, 0)) + _dir * (_half + 0.004) + V((0, 0, lcd.z * 0.55))
LOGO.rotation_euler = (r(90), 0, math.atan2(_dir.y, _dir.x) + r(90))
LOGO.scale = (min(1.0, (lcd.x * 0.8) / 0.82),) * 3
# ================================================================== B9–B10  S5 zoo: the gate, the rail visit
GATE = sc['GATE']; GX, GY = GATE
for n in ('GateLeafL', 'GateLeafR'):
    OB[n].hide_render = True; OB[n].hide_viewport = True
IRON = OB['GateLeafL']
def gate_leaf(name, hinge, sign):
    piv = bpy.data.objects.new(name + '_Hinge', None); C_FX.objects.link(piv); piv.location = hinge
    lf = IRON.copy(); C_FX.objects.link(lf); lf.name = name; lf.animation_data_clear(); lf.hide_render = False; lf.hide_viewport = False
    lf.rotation_euler = (0, 0, 0)
    d = IRON.data.vertices; xs = [v.co.x for v in d]; zs = [v.co.z for v in d]
    lf.scale = (1.4 / (max(xs) - min(xs)), 1.0, 2.0 / (max(zs) - min(zs))); lf.parent = piv
    lf.location = (sign * 0.7, 0, 0.05); return piv, lf
HL, LL = gate_leaf('GateL', V((GX - 1.4, GY, 0)), 1); HR, LR = gate_leaf('GateR', V((GX + 1.4, GY, 0)), -1)
for f, aL, aR in ((1150, 80, -80), (1176, 80, -80), (1200, 80, 0), (FEND, 80, 0)):
    HL.rotation_euler = (0, 0, r(aL)); HR.rotation_euler = (0, 0, r(aR)); HL.keyframe_insert('rotation_euler', frame=f); HR.keyframe_insert('rotation_euler', frame=f)
stance(1150, GX + 0.55, GY - 0.85, 0.0, 90)
stance(1243, GX - 0.2, -0.45, 0.0, 90)
legs(1150, 'stand'); legs(1242, 'stand'); legs(1243, 'stand'); legs(1482, 'stand')
body(1150, 2, 6, 10, 0, 0); body(1176, 10, 4, 24, 0, 10); body(1200, 6, 2, 6, 0, 0); body(1218, 2, 10, 0, 3, 0); body(1242, 2, 4, 0, 0, 0)
body(1243, 6, -6, 0, 0, 0); body(1300, 8, -10, 6, 4, 0); body(1374, 12, 8, 0, 6, 0); body(1390, 10, 4, -8, -4, 0); body(1440, 8, 0, 4, 2, 0); body(1482, 6, -4, 0, 0, 0)
fb(1150, 'wistful', 8); fb(1200, 'tender', 6); fb(1214, 'neutral', 6); fb(1222, 'brave', 6); fb(1235, 'soft_smile', 6)
fb(1243, 'delight', 6); fb(1300, 'grin', 6); fb(1340, 'tender', 6); fb(1374, 'laugh', 6); fb(1400, 'tender', 8); fb(1450, 'soft_smile', 8)
# flat palm pushes the right leaf shut (no grip)
BAR = lambda f: HR.matrix_world @ V((-0.95, 0, 1.0))
rest('R', 1150); rest('R', 1166)
setf(1176); p76 = HR.matrix_world @ V((-1.1, -0.04, 1.05)); setf(1200); p00 = HR.matrix_world @ V((-1.1, -0.04, 1.05))
hand('R', 1176, p76 + V((0, -0.05, 0)), WD(1176, (0.2, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 1200, p00 + V((0, -0.05, 0)), WD(1200, (0.2, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 1225, p00 + V((0, -0.05, 0)), WD(1225, (0.2, 0, 1)), V((0, 1, 0)), 1.0, 'out')
rest('R', 1240)
grip(RIGO, 1170, 'R', 'flat'); grip(RIGO, 1235, 'R', 'relaxed'); rest('L', 1150); rest('L', 1242)
# B10: kneels at the rail with a flat upturned palm; Winnie (grown) stands up with paws on the rail and nuzzles it
RAIL = V(sc['RAIL'])
PALM = W(1243, 0.52, -0.08, 1.22)
for f in (1243, 1482):
    hand('R', f, PALM, WD(f, (1, 0, 0.05)), V((0, 0, 1)), 1.0, 'out')
rest('L', 1243); rest('L', 1482)
grip(RIGO, 1243, 'R', 'flat'); grip(RIGO, 1243, 'L', 'cup')
WINZ, WINZ_ARM, WINZ_M = bear('WinnieZ', 0.72, (GX, GY - 1.2, 0), 90)
vz = walk_speed(WINZ, WINZ_ARM, ACT['WalkSlow'])
wz_act = strip_root(ACT['Walk'])
nla(WINZ_ARM, [(wz_act, 1150, 1200), (ACT['Stand_Idle_01'], 1200, 1243), (ACT['StandHind_Idle_01'], 1243, 1482),
               (strip_root(ACT['WalkSlow']), 1483, 1760), (ACT['Stand_Idle_02'], 1760, 1850)])
v_w = walk_speed(WINZ, WINZ_ARM, ACT['Walk'])
for f, p, rz in ((1150, V((GX - 0.7, GY - 1.6, 0)), 90), (1200, V((GX - 0.7, GY - 1.6, 0)) + V((0, v_w * 50, 0)), 90), (1242, V((GX - 0.7, GY - 1.6 + v_w * 50, 0)), 250),
                 (1243, V((PALM.x, 0.62, 0)), -90), (1482, V((PALM.x, 0.62, 0)), -90)):
    WINZ.location = p; WINZ.rotation_euler = (0, 0, r(rz)); WINZ.keyframe_insert('location', frame=f); WINZ.keyframe_insert('rotation_euler', frame=f)
# put her muzzle 7 cm beyond the palm at the nuzzle (f1374): shift the whole B10 placement
_h = bone_w(WINZ_ARM, 'RigHead_021', 1374); _d = (PALM + V((0, 0.10, 0.06))) - _h; _d.z = 0.0
for fc in iter_fcurves(WINZ.animation_data.action):
    if fc.data_path == 'location' and fc.array_index < 2:
        for k in fc.keyframe_points:
            if k.co.x >= 1243: k.co.y += _d[fc.array_index]; k.handle_left.y += _d[fc.array_index]; k.handle_right.y += _d[fc.array_index]
print('B10_SHIFT', _d)
# visitors: three OLDER copies (flat caps), backs to camera, behind him
VIS = []
for i, (dx, dy, tint) in enumerate(((-1.3, -2.0, 0.55), (0.9, -2.3, 0.15), (2.2, -1.9, 0.75))):
    rg, bd = char_copy(HUNT, HUNTB, f'Visitor{i}', tint)
    opose(rg, 1243, STANDH, root=(V((GX + dx, dy, 0)), 180)); opose(rg, 1300, OP(head=(6, 10 * (1 - i), 0), upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(12, 0, 0), forearmR=(12, 0, 0)))
    opose(rg, 1395, OP(head=(0, -30 if i == 1 else 8, 0), upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(12, 0, 0), forearmR=(12, 0, 0)))
    opose(rg, 1482, STANDH)
    show_tree([rg, bd], [(1243, 1482)]); VIS.append(rg)

# ================================================================== B11  S5 inside the enclosure: the ride
RIDE0 = V((GX - 2.6, 6.0, 0)); RIDE_DIR = V((1, 0, 0))
WINR, WINR_ARM, WINR_M = bear('WinnieR', 0.72, RIDE0, 0)
v_ws = walk_speed(WINR, WINR_ARM, ACT['WalkSlow'])
nla(WINR_ARM, [(ACT['Stand_Idle_01'], 1483, 1619), (strip_root(ACT['WalkSlow']), 1619, 1760), (ACT['Stand_Idle_02'], 1760, 1850)])
for f, p in ((1483, RIDE0), (1619, RIDE0), (1760, RIDE0 + RIDE_DIR * v_ws * 141), (1845, RIDE0 + RIDE_DIR * v_ws * 141)):
    WINR.location = p; WINR.keyframe_insert('location', frame=f)
for fc in iter_fcurves(WINR.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
show_tree([WINZ] + WINZ_M, [(1150, 1482)]); show_tree([WINR] + WINR_M, [(1483, 1845)])
# the boy (free CC-BY child asset, rebuilt FK chain from v101) seated on her back, back three-quarter only
KID0 = OB['Kid']
KID_RZ_RIDE = 90; KID_RZ_BED = 45   # bedroom: three-quarter toward his drawing and the camera
KS_TH = ((15, 0, -81), (15, 0, 81)); KS_SH = ((-15, 0, 20), (-15, 0, -20));   # astride, thighs resting on the fur (max 5 mm into the fur shell, measured)
KS_UA = ((40, 0, -10), (40, 0, 10)); KS_FA = ((30, 0, 0), (30, 0, 0))   # astride
KH_UA = ((15, 0, -22), (15, 0, 22)); KH_FA = ((40, 0, -92), (40, 0, 92)); KH_HA = ((-45, 0, -15), (-45, 0, 15))   # v5: arms wrap the teddy, one hand under its belly, one at its side (tested in the shot cameras)   # both forearms wrapped round the teddy at his chest (client v4 review, stills)
KT_LOC = (0.0, -0.13, 0.66); KT_ROT = (0, 0, 90)
for o in tree(KID0): o.animation_data_clear()
def baim(ctrl, arm, f, dirs):
    setf(f)
    def PB(p): return next(b for b in arm.pose.bones if b.name.startswith(p + '_') or b.name == p)
    rot_c = ctrl.matrix_world.to_quaternion(); arm_inv = arm.matrix_world.to_quaternion().inverted()
    for name, d in dirs.items():
        pb = PB(name); pb.rotation_mode = 'XYZ'
        dw = rot_c @ V(d).normalized(); da = arm_inv @ dw
        M0m = (pb.parent.matrix @ pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local) if pb.parent else pb.bone.matrix_local
        M0 = M0m.to_quaternion(); y0 = M0 @ V((0, 1, 0)); q = y0.rotation_difference(da)
        pb.rotation_euler = (M0.inverted() @ q @ M0).to_euler('XYZ'); upd(); pb.keyframe_insert('rotation_euler', frame=f)
def mirror(dd):
    out = {}
    for k, v in dd.items():
        out[k] = v
        if k.endswith('.l'): out[k[:-2] + '.r'] = (-v[0], v[1], v[2])
    return out
SITD = {'c_spine_01.x': (0, -0.12, 1), **mirror({'thigh_stretch.l': (0.5, -0.8, -0.3), 'leg_stretch.l': (0.15, -0.15, -1), 'arm_stretch.l': (0.22, -0.35, -0.9), 'forearm_stretch.l': (0.05, -0.6, -0.8)})}
HUGD = {'c_spine_01.x': (0, -0.55, 0.85), **mirror({'thigh_stretch.l': (0.5, -0.8, -0.3), 'leg_stretch.l': (0.15, -0.15, -1), 'arm_stretch.l': (0.35, -0.9, -0.2), 'forearm_stretch.l': (-0.55, -0.8, -0.1)})}
# director review _v2: the old doll child is retired; Christopher is the real 3D kid (CHILD_OVERALLS Tripo HD, landmark rig)
show_tree(tree(KID0), [(FEND + 5, FEND + 6)])
def append_kid(name):
    with bpy.data.libraries.load(os.path.join(AS, 'kid_rig.blend'), link=False) as (src, dst):
        dst.objects = ['Rig', 'Body']
    rig, body = dst.objects
    rig.name = name + '_rig'; body.name = name + '_body'
    C_CH.objects.link(rig); C_CH.objects.link(body)
    body.parent = rig; body.modifiers['Armature'].object = rig
    for b in rig.pose.bones: b.rotation_mode = 'XYZ'
    return rig, body
KIDR, KIDRB = append_kid('KidRide')
KHIPZ = KIDR.data.bones['hips'].head_local.z
setf(1650); upd()
cb = WINR_ARM.pose.bones['RigSpine2_012']; back = (WINR_ARM.matrix_world @ cb.matrix).translation.copy()
dg = bpy.context.evaluated_depsgraph_get()
hit, hp, hn, hi, ho, hm = sc.ray_cast(dg, back + V((0, 0, 3)), V((0, 0, -1)))
topz = hp.z if hit else back.z + 0.1
print('BEAR_BACK', back, hit, topz, ho.name if ho else None)
_hd = (WINR_ARM.matrix_world @ WINR_ARM.pose.bones['RigHead_021'].head) - back; _hd.z = 0
KTH = math.atan2(_hd.x, -_hd.y)          # the rig faces -Y at rz 0; face where the bear's head points
KIDR.matrix_world = Matrix.Translation((back.x, back.y, topz + 0.10 - KHIPZ)) @ Matrix.Rotation(KTH, 4, 'Z'); upd()
_mw = KIDR.matrix_world.copy(); KIDR.parent = WINR; KIDR.matrix_parent_inverse = WINR.matrix_world.inverted(); KIDR.matrix_basis = _mw
base = KIDR.location.copy()
for f in range(1483, 1846, 12):
    bob = 0.012 * math.sin((f - 1619) / 12 * math.pi) if 1619 <= f <= 1760 else 0.0
    KIDR.location = base + V((0, 0, bob)); KIDR.keyframe_insert('location', frame=f)
KSIT = OP(thighL=KS_TH[0], thighR=KS_TH[1], shinL=KS_SH[0], shinR=KS_SH[1], spine=(6, 0, 0), spine1=(4, 0, 0), head=(-6, 0, 0),
          upperarmL=KS_UA[0], upperarmR=KS_UA[1], forearmL=KS_FA[0], forearmR=KS_FA[1])
KSIT2 = dict(KSIT); KSIT2['spine'] = (14, 0, 0); KSIT2['head'] = (-14, 8, 0)
KPATU = dict(KSIT); KPATU['upperarmR'] = (55, 0, 30); KPATU['forearmR'] = (40, 0, 0)          # hand up
KPATD = dict(KSIT); KPATD['upperarmR'] = (18, 0, 22); KPATD['forearmR'] = (25, 0, 0); KPATD['head'] = (10, 0, 0)   # pats her fur
KLAUGH = dict(KSIT); KLAUGH['spine'] = (-6, 0, 0); KLAUGH['head'] = (-20, 0, 6); KLAUGH['upperarmL'] = (55, 0, -25)
for f, pz in ((1483, KSIT), (1530, KSIT), (1545, KPATU), (1556, KPATD), (1567, KPATU), (1578, KPATD), (1589, KPATU), (1600, KPATD), (1615, KSIT),
              (1635, KLAUGH), (1665, KLAUGH), (1690, KSIT), (1700, KSIT2), (1725, KPATU), (1737, KPATD), (1750, KSIT), (1780, KLAUGH), (1810, KSIT), (1845, KSIT)): opose(KIDR, f, pz)   # he pats Winnie and laughs
_kl = bpy.data.lights.new('KidKey', 'AREA'); _kl.size = 0.6; _kl.energy = 22; _kl.color = srgb('#FFE8D0')
KKEY = OB.new('KidKey', _kl); C_CH.objects.link(KKEY); setf(1483); upd()
_hh = KIDR.matrix_world @ KIDR.pose.bones['head'].head; _kf = KIDR.matrix_world.to_3x3() @ V((0, -1, 0)); _kf.z = 0; _kf.normalize()
KKEY.location = _hh + _kf * 0.9 + V((0, 0, 0.35)); KKEY.rotation_euler = (_hh - KKEY.location).to_track_quat('-Z', 'Y').to_euler(); upd()
child_of(KKEY, KIDR, 'hips', 1483); show_ranges(KKEY, [(1483, 1845)])                   # his face lit (it was backlit)
show_tree([KIDR, KIDRB], [(1483, 1845)])

# ================================================================== B12  S6 bedroom: the plain teddy renamed
KIDB, KIDBB = append_kid('KidBed'); KIDB_OBJS = [KIDB, KIDBB]
_md = KIDBB.data; KIDBB.data = KIDRB.data; bpy.data.meshes.remove(_md)          # one shared kid mesh (package size)
for _o in tree(KID0): bpy.data.objects.remove(_o)                                    # the retired doll child leaves the file
BEDD = sc['BED']
KIDB.location = (x6 + 1.0, 0.35, 0.0); KIDB.rotation_euler = (0, 0, r(KID_RZ_BED))
KHUG = OP(upperarmL=KH_UA[0], upperarmR=KH_UA[1], forearmL=KH_FA[0], forearmR=KH_FA[1], handL=KH_HA[0], handR=KH_HA[1], spine=(4, 0, 0), head=(6, 0, 0))
KHUG2 = dict(KHUG); KHUG2['head'] = (2, 0, 12); KHUG2['spine1'] = (0, 0, 4)
KLEAN = dict(KHUG); KLEAN['head'] = (-8, 0, 0); KLEAN['spine'] = (-3, 0, 0)
KSQZ = dict(KHUG); KSQZ['spine'] = (12, 0, 0); KSQZ['spine1'] = (6, 0, 0); KSQZ['head'] = (20, 0, 10)      # squeezes the teddy, cheek on its head
KUP = dict(KHUG); KUP['spine'] = (-3, 0, 0); KUP['head'] = (-14, 0, -4)                                         # looks up, happy
for f, pz in ((1846, KHUG), (1897, KLEAN), (1960, KHUG2), (2010, KHUG), (2060, KSQZ), (2100, KSQZ), (2135, KUP), (2157, KUP),
              (2500, KHUG), (2535, KSQZ), (2585, KSQZ), (2625, KUP), (2690, KUP), (2730, KHUG2), (FEND, KUP)): opose(KIDB, f, pz)   # he acts: hug squeeze, looks up (no still hold)
show_tree(KIDB_OBJS, [(1846, 2157), (2500, FEND)])
TEDDY = OB['teddy'] if 'teddy' in OB else None
TED = OB['Teddy_bears'] if 'Teddy_bears' in OB else None
TEDSRC = OB.get('teddy')
# plain beige teddy (Sketchfab "Teddy bears" by hectopod: use the plain one; recolour beige)
TB = OB['teddy']
TB6 = TB.copy(); C_FX.objects.link(TB6); TB6.name = 'Teddy6'
for i, sl in enumerate(TB6.material_slots):
    if sl.material:
        m2 = sl.material.copy(); tint_mat(m2, '#D9B98A', 0.6); sl.link = 'OBJECT'; sl.material = m2
d = TB.dimensions; TS = 0.36 / max(d)
TB6.scale = (TS, TS, TS)
TB6.parent = KIDB; TB6.matrix_parent_inverse = Matrix.Identity(4)
TB6.rotation_mode = 'XYZ'; TB6.rotation_euler = (0, 0, r(-90)); TB6.scale = (TS * 0.60,) * 3   # faces out, clutched at his chest, whole
setf(1960); upd()
_ch = KIDB.matrix_world @ KIDB.pose.bones['chest'].head; _fw = KIDB.matrix_world.to_3x3() @ V((0, -1, 0)); _fw.z = 0; _fw.normalize()
_tg = _ch + _fw * 0.11 + V((0, 0, -0.03))   # v5: lower, into his arms
for _ in range(2):
    _c = sum((TB6.matrix_world @ V(b_) for b_ in TB6.bound_box), V()) / 8
    TB6.matrix_world.translation += (_tg - _c); upd()
_tw = TB6.matrix_world.copy(); TB6.parent_type = 'BONE'; TB6.parent_bone = 'chest'; upd(); TB6.matrix_world = _tw; upd()   # moves with his chest (hug squeeze)
show_ranges(TB6, [(1846, 2157), (2500, FEND)])
# paper tag on a ribbon: "Edward" struck through, "Winnie" written on (stroke reveal by a moving mask)
FONT_H = os.path.join(AS, 'Caveat.ttf')
def ink_text(name, body, size, loc, rot, parent=None, reveal=None, col='#14234A'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(FONT_H, check_existing=True)
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o)
    if parent: o.parent = parent
    o.location = V(loc); o.rotation_euler = [r(a) for a in rot]
    m = bpy.data.materials.new(name + '_M'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    Pn = N['Principled BSDF']; Pn.inputs['Base Color'].default_value = (*srgb(col), 1); Pn.inputs['Roughness'].default_value = 0.3
    if reveal:
        tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0])
        vv = N.new('ShaderNodeValue'); vv.name = 'Reveal'
        cmp = N.new('ShaderNodeMath'); cmp.operation = 'LESS_THAN'; L.new(sx.outputs['X'], cmp.inputs[0]); L.new(vv.outputs[0], cmp.inputs[1])
        L.new(cmp.outputs[0], Pn.inputs['Alpha'])
        for f, v in reveal:
            vv.outputs[0].default_value = v; vv.outputs[0].keyframe_insert('default_value', frame=f)
    cu.materials.append(m); return o
TAG6 = plane_obj('TeddyTag', 0.075, 0.045, bpy.data.materials.get('Paper') or mat_basic('Paper', '#F7EEDC', 0.6), C_FX)
TAG6.parent = TB6; TAG6.location = (0.0, -0.12 / TS, 0.05 / TS); TAG6.rotation_euler = (r(90), 0, r(180)); TAG6.scale = (1 / TS,) * 3
T_ED = ink_text('TagEdward', 'Edward', 0.02, (0, 0.006, 0.0005), (0, 0, 0), TAG6, col='#3A3A44')
T_STRIKE = ink_text('TagStrike', '~~~~~~~~', 0.02, (0, 0.006, 0.001), (0, 0, 0), TAG6, reveal=[(1, 0), (2000, 0), (2012, 1.05)], col='#14234A')
T_WIN = ink_text('TagWinnie', 'Winnie', 0.022, (0, -0.012, 0.001), (0, 0, 0), TAG6, reveal=[(1, 0), (2008, 0), (2030, 1.05)], col='#14234A')
for o in (TAG6, T_ED, T_STRIKE, T_WIN): show_ranges(o, [(1846, 2157), (2500, FEND)])
# crayon drawing of the black bear on the wall: our own image (made from the v101 ink sketch, tinted crayon)
DRAW = OB['BearDrawing']
M_DRAW = bpy.data.materials.new('Drawing'); M_DRAW.use_nodes = True
Nd = M_DRAW.node_tree.nodes; Ld = M_DRAW.node_tree.links; Pd = Nd['Principled BSDF']
ti = Nd.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.join(AS, 'sketch.png')); ti.extension = 'CLIP'
mxd = Nd.new('ShaderNodeMix'); mxd.data_type = 'RGBA'; mxd.inputs[6].default_value = (*srgb('#FBF4E4'), 1); mxd.inputs[7].default_value = (*srgb('#2B1E16'), 1)
Ld.new(ti.outputs['Alpha'], mxd.inputs[0]); Ld.new(mxd.outputs[2], Pd.inputs['Base Color']); Pd.inputs['Roughness'].default_value = 0.8
DRAW.data.materials.clear(); DRAW.data.materials.append(M_DRAW)
for l in DRAW.data.uv_layers[0].data: l.uv = (l.uv[0] / 0.84 + 0.5, l.uv[1] / 0.60 + 0.5)

# ================================================================== B13–B14  S7 the desk: hands write; pages flutter; push into the ink
DT = sc['DESK_TOP']
# director review v3: the father is seen at the desk, so the desk must be a real desk height (it was 1.0 m): lower it to 0.78 m
# with everything standing on it (lamp, books, inkwell, loose pages); window and walls stay
DT_NEW = 0.78
_dk = OB['Desk7']; upd()
_bb = [_dk.matrix_world @ V(c) for c in _dk.bound_box]; _x0 = min(p.x for p in _bb) - 0.05; _x1 = max(p.x for p in _bb) + 0.05
_y0 = min(p.y for p in _bb) - 0.05; _y1 = max(p.y for p in _bb) + 0.05; _z0 = min(p.z for p in _bb)
for _o in [o for o in bpy.data.collections['S7'].all_objects if o.type == 'MESH' and o is not _dk and o.parent is None]:
    _ob = [_o.matrix_world @ V(c) for c in _o.bound_box]
    if min(p.z for p in _ob) >= DT - 0.03 and max(p.z for p in _ob) < 2.0 and _x0 <= sum(p.x for p in _ob) / 8 <= _x1 and _y0 <= sum(p.y for p in _ob) / 8 <= _y1:
        _o.location.z -= (DT - DT_NEW); print('DESK_ITEM', _o.name)
_dk.scale.z *= (DT_NEW - _z0) / (DT - _z0); upd()
DT = DT_NEW; sc['DESK_TOP'] = DT
F_DY = 0.0; F_HIP = 0.56      # father's pelvis over the seat (seat top 0.45)
# director review v3: the father is SEEN (OLDER cast rig), seated at the desk, face visible; the arms reach the page by IK
FATH, FATHB = char_copy(HUNT, HUNTB, 'Father')
FIK = {}
for s_ in ('R', 'L'):
    tgt = bpy.data.objects.new('FIK_' + s_, None); C_CH.objects.link(tgt); pol = bpy.data.objects.new('FPole_' + s_, None); C_CH.objects.link(pol)
    ik = FATH.pose.bones['forearm' + s_].constraints.new('IK'); ik.target = tgt; ik.pole_target = pol; ik.chain_count = 2; ik.use_tail = True; ik.pole_angle = r(-90)
    FIK[s_] = (tgt, pol)
FS = V((x7, 0.88, 0.0))           # seated, facing +Y toward the desk
FHIPZ = FATH.data.bones['hips'].head_local.z
FATH.location = (FS.x, FS.y + F_DY, F_HIP - FHIPZ); FATH.rotation_euler = (0, 0, r(180))     # the rig faces -Y at rz 0
# SEATING RULE: the chair faces the desk like him (backrest behind him), seat centre under his pelvis
CH7 = OB['Chair7']; CH7.rotation_mode = 'XYZ'; CH7.rotation_euler = (0, 0, r(180)); CH7.location = (x7, FS.y + 0.03, CH7.location.z)
FSEAT = OP(thighL=(90, 0, 4), thighR=(90, 0, -4), shinL=(-90, 0, 0), shinR=(-90, 0, 0), spine=(8, 0, 0), spine1=(4, 0, 0), chest=(2, 0, 0), neck=(4, 0, 0), head=(16, 0, 0))
FLOOK = dict(FSEAT); FLOOK['head'] = (2, 0, 6); FLOOK['neck'] = (0, 0, 0)          # looks up from the page, a small smile of thought
for f, pz in ((2158, FSEAT), (2290, FSEAT), (2304, FLOOK), (2345, FLOOK), (2360, FSEAT), (2391, FSEAT)): opose(FATH, f, pz)
PAGE_C = V((x7 + 0.02, 1.42, DT + 0.002))
def fhand(side, f, wrist):
    tgt, pol = FIK[side]; sg = 1 if side == 'R' else -1     # facing +Y: his right is +X
    tgt.location = wrist; pol.location = FS + V((sg * 0.6, 0.1, 0.4))
    tgt.keyframe_insert('location', frame=f); pol.keyframe_insert('location', frame=f)
for f in range(2158, 2392, 6):
    k = (f - 2158) / 6
    wob = V((0.012 * math.sin(k * 1.9), 0.006 * math.cos(k * 2.7), 0.004 * abs(math.sin(k * 1.3))))
    travel = V((min(0.12, max(-0.06, -0.06 + (f - 2216) * 0.0012)) if f > 2216 else -0.06, 0, 0))
    lift = V((0, 0, 0.025)) if 2276 <= f <= 2290 else V((0, 0, 0))
    fhand('R', f, PAGE_C + V((0.07, -0.16, 0.05)) + travel + wob + lift)
    fhand('L', f, PAGE_C + V((-0.2, -0.12, 0.03)))
show_tree([FATH, FATHB], [(2158, 2391)])
PEN = relink(OB['pen'], C_FX); PEN.parent = None; pd = PEN.dimensions; PEN.scale = (0.14 / max(pd),) * 3
setf(2158); _hb = FATH.pose.bones['handR']; _ht = FATH.matrix_world @ _hb.tail; _hh = FATH.matrix_world @ _hb.head
PEN.location = _hh + (_ht - _hh) * 0.75 + V((0, 0, -0.01)); PEN.rotation_euler = (r(-55), 0, r(10)); upd()
child_of(PEN, FATH, 'handR', 2158)
show_ranges(PEN, [(2158, 2391)])
# the pages: the sketch page (real bear among snowy pines), handwritten line "Christopher", loose pages that flutter
M_PAGE = bpy.data.materials.new('Page'); M_PAGE.use_nodes = True
Np = M_PAGE.node_tree.nodes; Lp = M_PAGE.node_tree.links; Pp = Np['Principled BSDF']
tip = Np.new('ShaderNodeTexImage'); tip.image = ti.image; tip.extension = 'CLIP'
_uv = Np.new('ShaderNodeTexCoord'); _mp = Np.new('ShaderNodeMapping'); _mp.inputs['Scale'].default_value = (1.08, 1.45, 1.0); _mp.inputs['Location'].default_value = (-0.04, 0.0, 0.0)
Lp.new(_uv.outputs['UV'], _mp.inputs[0]); Lp.new(_mp.outputs[0], tip.inputs[0])
rv = Np.new('ShaderNodeValue'); rv.name = 'SketchReveal'
for f, v in ((1, 0.0), (2330, 0.0), (2400, 1.0)):
    rv.outputs[0].default_value = v; rv.outputs[0].keyframe_insert('default_value', frame=f)
mxa = Np.new('ShaderNodeMath'); mxa.operation = 'MULTIPLY'; Lp.new(tip.outputs['Alpha'], mxa.inputs[0]); Lp.new(rv.outputs[0], mxa.inputs[1])
mxp = Np.new('ShaderNodeMix'); mxp.data_type = 'RGBA'; mxp.inputs[6].default_value = (*srgb('#F7EEDC'), 1); mxp.inputs[7].default_value = (*srgb('#14234A'), 1)
Lp.new(mxa.outputs[0], mxp.inputs[0]); Lp.new(mxp.outputs[2], Pp.inputs['Base Color']); Pp.inputs['Roughness'].default_value = 0.55
PAGE = plane_obj('SketchPage', 0.21, 0.297, M_PAGE, C_FX); PAGE.location = PAGE_C + V((0.05, 0.08, 0)); PAGE.rotation_euler = (0, 0, r(-4))
LINE = ink_text('PageChristopher', 'Christopher', 0.024, PAGE_C + V((0.0, -0.06, 0.001)), (0, 0, -4), None, reveal=[(1, 0), (2296, 0), (2330, 1.05)])
LINE2 = ink_text('PageWinnie', 'Winnie', 0.03, PAGE_C + V((0.005, 0.212, 0.0012)), (0, 0, -4), None, reveal=[(1, 0), (2400, 0), (2430, 1.05)])
UNDER = ink_text('PageUnderline', '______', 0.03, PAGE_C + V((0.005, 0.205, 0.0013)), (0, 0, -4), None, reveal=[(1, 0), (2612, 0), (2626, 1.05)])
loose = []
for i in range(3):
    lp = plane_obj(f'Loose{i}', 0.21, 0.297, bpy.data.materials.get('Paper') or mat_basic('Paper', '#F7EEDC', 0.6), C_FX)
    p0 = PAGE_C + V((0.27 + i * 0.03, 0.12 - i * 0.01, 0.004 + i * 0.002)); r0 = (0, 0, r(8 - 6 * i))
    lp.location = p0; lp.rotation_euler = r0; lp.keyframe_insert('location', frame=2392); lp.keyframe_insert('rotation_euler', frame=2392)
    lp.location = p0 + V((0.25 + i * 0.12, 0.05 - i * 0.04, 0.22 + i * 0.07)); lp.rotation_euler = (r(40 + 15 * i), r(-25 - 10 * i), r(30 * i))
    lp.keyframe_insert('location', frame=2425); lp.keyframe_insert('rotation_euler', frame=2425)
    lp.location = V((x7 + 0.55 + i * 0.2, 1.4 - i * 0.1, 0.004 + i * 0.002)); lp.rotation_euler = (0, 0, r(25 * i))
    lp.location.z = DT + 0.003 + i * 0.002 if i < 2 else 0.003
    lp.keyframe_insert('location', frame=2450); lp.keyframe_insert('rotation_euler', frame=2450)
    show_ranges(lp, [(2158, FEND)]); loose.append(lp)
TB7 = TB6.copy(); C_FX.objects.link(TB7); TB7.name = 'Teddy7'; TB7.parent = None; TB7.animation_data_clear()
TB7.location = (x7 + 0.58, 1.74, DT); TB7.rotation_euler = (0, 0, r(-140)); TB7.scale = (TS, TS, TS)
show_ranges(TB7, [(2158, FEND)])
# the logo ink stamp on the page (second placement), f2640-2760
M_STAMP = bpy.data.materials.new('Stamp'); M_STAMP.use_nodes = True
Nst = M_STAMP.node_tree.nodes; Lst = M_STAMP.node_tree.links; Pst = Nst['Principled BSDF']
lis = Nst.new('ShaderNodeTexImage'); lis.image = bpy.data.images.load('/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png'); lis.extension = 'CLIP'
Lst.new(lis.outputs['Color'], Pst.inputs['Base Color']); Lst.new(lis.outputs['Alpha'], Pst.inputs['Alpha'])
STAMP = plane_obj('LogoStamp', 0.06, 0.06 * ih / iw, M_STAMP, C_FX); STAMP.location = PAGE_C + V((0.11, 0.175, 0.0015)); STAMP.rotation_euler = (0, 0, r(-4))
for f, s_ in ((1, 0.01), (2639, 0.01), (2646, 1.2), (2652, 1.0)):
    STAMP.scale = (s_, s_, 1); STAMP.keyframe_insert('scale', frame=f)
show_ranges(STAMP, [(FEND + 5, FEND + 6)])   # client rule Dec 28: no logo, ever
# ghost silhouette of the soldier (cyan, translucent) rising from the page on "real zoo animal" (f2412-2550)
M_GHOST = bpy.data.materials.new('Ghost'); M_GHOST.use_nodes = True
Ng = M_GHOST.node_tree.nodes; Lg = M_GHOST.node_tree.links
for n in list(Ng):
    if n.type == 'BSDF_PRINCIPLED': Ng.remove(n)
eg = Ng.new('ShaderNodeEmission'); eg.inputs['Color'].default_value = (*srgb(CYAN), 1); eg.inputs['Strength'].default_value = 2.0
tg = Ng.new('ShaderNodeBsdfTransparent'); lw_ = Ng.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.35
gv = Ng.new('ShaderNodeValue'); gv.name = 'GhostA'
mg = Ng.new('ShaderNodeMath'); mg.operation = 'MULTIPLY'; Lg.new(lw_.outputs['Facing'], mg.inputs[0]); Lg.new(gv.outputs[0], mg.inputs[1])
ms_ = Ng.new('ShaderNodeMixShader'); Lg.new(mg.outputs[0], ms_.inputs[0]); Lg.new(tg.outputs[0], ms_.inputs[1]); Lg.new(eg.outputs[0], ms_.inputs[2])
Lg.new(ms_.outputs[0], Ng['Material Output'].inputs[0])
for f, v in ((1, 0.0), (2412, 0.0), (2430, 0.9), (2520, 0.9), (2550, 0.0)):
    gv.outputs[0].default_value = v; gv.outputs[0].keyframe_insert('default_value', frame=f)
GH, GH_M = main_copy('Ghost')
for o in GH_M:
    for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = M_GHOST
    o.visible_shadow = False
key_pose(GH, 2392, {'LeftUpLeg': (2, 0, 0), 'RightUpLeg': (2, 0, 0), 'LeftLeg': (-3, 0, 0), 'RightLeg': (-3, 0, 0), 'Spine': (4, 0, 0), 'Head': (8, 20, 0)})   # standing (no kneel)
GHS = 0.12
for f, z in ((2392, 0.0), (2412, 0.0), (2550, 0.09)):
    GH.location = PAGE_C + V((0.02, 0.14, z + 0.004)); GH.rotation_euler = (0, 0, r(-70)); GH.scale = (GHS,) * 3
    GH.keyframe_insert('location', frame=f)
GWIN, GWIN_ARM, GWIN_M = bear('GhostBear', 0.72 * GHS, PAGE_C + V((0.09, 0.15, 0.004)), 200)
nla(GWIN_ARM, [(ACT['Stand_Idle_01'], 2392, 2560)])
for o in GWIN_M:
    for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = M_GHOST
    o.visible_shadow = False
for f, z in ((2412, 0.004), (2550, 0.094)):
    GWIN.location.z = PAGE_C.z + z; GWIN.keyframe_insert('location', frame=f)
show_tree([GH] + GH_M + [GWIN] + GWIN_M, [(FEND + 5, FEND + 6)])   # director review: no translucent ghost

# ================================================================== cap + collars (after all copies exist)
CAPM = None   # director review: the cap read as a clay blob -> no cap
# collars on every bear that wears one (from the naming on: B5 on the cub, then Winnie)
for (arm, nm, s_c, tag_on) in ((CUBP_ARM, 'CollarP', 1.0, True), (WINY_ARM, 'CollarY', 1.0, True), (WINZ_ARM, 'CollarZ', 1.0, True), (WINR_ARM, 'CollarR', 1.0, True)):
    col_, tag_ = collar_for(arm, nm, s_c)
    attach_neck(col_, arm, 1.0, (0, 0.05, 0), (90, 0, 0))
    attach_neck(tag_, arm, 1.0, (0, 0.05, -0.68), (0, 0, 0))
    if nm == 'CollarP':
        txt = ink_text('TagText', 'WINNIE', 0.09, (0, 0, -0.016), (180, 0, 0), tag_, col='#3A2410')
        txt.data.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', check_existing=True)
        for f, a in ((1, 0), (690, 0), (697, 200), (703, 180)):
            tag_.rotation_euler = (0, r(a), 0); tag_.keyframe_insert('rotation_euler', frame=f)
        show_ranges(txt, [(526, 743)])
    rng = {'CollarP': [(526, 743)], 'CollarY': [(744, 1149)], 'CollarZ': [(1150, 1482)], 'CollarR': [(1483, 1845)]}[nm]
    show_ranges(col_, rng); show_ranges(tag_, rng)

# ================================================================== key MAIN: body, legs, root, face, blinks
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: key_pose(RIGO, f, BPOSE[f])
hips = RIGO.pose.bones[P + 'Hips']
for f in sorted(LEGS):
    d_ = LEGS[f]; key_pose(RIGO, f, {k: v for k, v in d_.items() if not k.startswith('_')})
    hips.location = (0, -d_['_d'], 0); hips.keyframe_insert('location', frame=f)
keys = {}
for (f, x, y, z, yaw) in sorted(STANCES): keys[f] = (x, y, z, yaw)
for (f0, f1, p0, p1) in WALK.values():
    x, y, z, yaw = stance_at(f0); keys[f0] = (p0[0], p0[1], z, yaw); keys[f1] = (p1[0], p1[1], z, yaw)
for f in sorted(keys):
    x, y, z, yaw = keys[f]
    GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, r(yaw))
    GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
walk_starts = {w[0] for w in WALK.values()}
for fc in iter_fcurves(GROOT.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR' if int(k.co.x) in walk_starts else 'CONSTANT'
def hold_gaps(idb, gap=40, path_filter=None):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if path_filter and not any(p_ in fc.data_path for p_ in path_filter): continue
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
hold_gaps(RIGO, 60, ['Hips', 'UpLeg', 'Leg"', 'Foot'])
CH.face_beats(BODY, FACE, FEND)
CH.blinks(BODY, [430, 470, 520, 560, 635, 715, 760, 850, 930, 985, 1040, 1100, 1160, 1212, 1270, 1330, 1440, 1470])
# MAIN only on screen f415-1482 (plus his copies)
MAIN_VIS = [RIGO] + [o for o in OB if o.parent == RIGO and o.type == 'MESH' and o.name != 'Main_Footwear']
for o in MAIN_VIS: show_ranges(o, [(598, 1482)])   # client change: the soldier appears only when the VO introduces him
show_tree([HUNT, HUNTB], [(1, 641)])

# ================================================================== devices (rings, readout, route arc) + compositor outlines + grade
vl.use_pass_object_index = True
def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s_ in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s_, s_, s_); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)
def ring(name, radius, col, f_in, f_out, minor=0.004, strength=10.0, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    o.location = V(loc); o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o
RINGS = []
# D8 lime ring round the cub's head on "cub" (f191), round the boy on "Christopher" (f1776)
RINGS.append((ring('RingCub', 0.16, LIME, 191, 236, 0.005), lambda f: bone_w(CUBF_ARM, 'RigHead_021', f))); RINGS[-1][0].animation_data_clear(); RINGS[-1][0].hide_render = True   # no rings (client)
RINGS.append((ring('RingBoy', 0.42, LIME, 1776, 1812, 0.008), lambda f: HB(KIDR, 'chest', f))); RINGS[-1][0].animation_data_clear(); RINGS[-1][0].hide_render = True
# D6 floating "$20" readout over the note on "sold" (f577-610)
def readout(name, body, size, loc, f_in, f_out):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.004
    cu.font = bpy.data.fonts.load('/home/user/Muhammed/blender/assets/fonts/Montserrat-ExtraBold.ttf', check_existing=True)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', CREAM, 5.0)); o.location = V(loc)
    o.visible_shadow = False; pop(o, f_in, 8, f_out=f_out, over=1.25); return o
RD20 = readout('Readout20', '$20', 0.09, NOTE_P + V((0, 0, 0.16)), 577, 612)
RD20.rotation_euler = (math.radians(90), 0, math.atan2(0.42, 1.08)); RD20.location = NOTE_P + V((0, 0.02, 0.17))   # upright, facing the B4 camera (flat it read as junk on the floor)
# D7 dotted cyan route arc from the bow over the sea on "overseas" (f967-1000)
M_DOT = emit_mat('RouteDot', CYAN, 8.0)
ship = OB['Troopship']; sw = ship.matrix_world
DOTS = []
for k in range(24):
    t = k / 23.0
    p = V((x4 - 40 - t * 140, -30 - t * 160, 6 + 40 * math.sin(t * math.pi)))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.6); me = bpy.data.meshes.new('Dot'); bm.to_mesh(me); bm.free(); me.materials.append(M_DOT)
    o = OB.new(f'RouteDot{k:02d}', me); C_DEV.objects.link(o); o.location = p; o.visible_shadow = False
    pop(o, 967 + k, 4, f_out=1000 + k // 3, over=1.4); DOTS.append(o)
# compositor outlines by object index
IDX = {'cubC': 2, 'tag': 3, 'winY': 4, 'sign': 5, 'winZ': 6, 'teddy': 7, 'page': 8}
for o in CUBF_M: o.pass_index = 2
for o in C_CH.objects:
    if o.name.startswith('CollarP_Tag'): o.pass_index = 3
for o in WINY_M: o.pass_index = 4
OB['ArchBoard'].pass_index = 5; OB['ArchText'].pass_index = 5; OB['ArchText2'].pass_index = 5
for o in WINZ_M: o.pass_index = 6
TB6.pass_index = 7
for o in [PAGE] + loose: o.pass_index = 8
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
Nc = ng.nodes; Lk = ng.links
for _vl in sc.view_layers: _vl.use_pass_object_index = True
rl_ = Nc.new('CompositorNodeRLayers'); out_ = Nc.new('NodeGroupOutput'); rl_.scene = sc; rl_.layer = vl.name
print('RL_OUTS', [o.name for o in rl_.outputs])
cur = rl_.outputs['Image']
DEV = []
def on(f, hold=24, peak=1.0, rr=6): return [(1, 0.0), (f, 0.0), (f + rr, peak), (f + rr + hold, peak * 0.85), (f + 2 * rr + hold, 0.0)]
DEV.append(('young_bear', 2, CYAN, on(347, 18)))
DEV.append(('tag', 3, LIME, on(690, 26)))
DEV.append(('mascot', 4, LIME, on(769, 25)))
DEV.append(('zoo_sign', 5, LIME, on(1195, 24)))
DEV.append(('famous', 6, LIME, on(1290, 24)))
DEV.append(('teddy', 7, LIME, on(2058, 26)))
DEV.append(('stories', 8, LIME, on(2250, 24)))
def comp_dev(name, idx, col, ramp):
    global cur
    idm = Nc.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = Nc.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = Nc.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = Nc.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = Nc.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = Nc.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = Nc.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = Nc.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = Nc.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = Nc.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
KIDRB.pass_index = 9
DEV = [('cub', 2, LIME, on(180, 38, 1.0, 18)), ('boy', 9, LIME, on(1765, 36, 1.0, 18))]   # client change: the highlight is the subject's own neon outline during its line (0.3 s fades); no rings
for d_ in DEV: comp_dev(*d_)
# steam wipes at the two set changes (forest -> platform, dock -> zoo): a soft white-out in the compositor
wv_ = Nc.new('ShaderNodeValue'); wv_.name = 'SteamWipe'
for f, v in ((1, 0.0), (400, 0.0), (426, 0.0), (1136, 0.0), (1160, 0.0)):   # director review: no fog frames (straight cuts)
    wv_.outputs[0].default_value = v; wv_.outputs[0].keyframe_insert('default_value', frame=f)
wmx = Nc.new('ShaderNodeMix'); wmx.data_type = 'RGBA'; wmx.name = 'SteamMix'
Lk.new(wv_.outputs[0], wmx.inputs['Factor']); Lk.new(cur, wmx.inputs[6]); wmx.inputs[7].default_value = (0.93, 0.95, 0.97, 1)
cur = wmx.outputs[2]
gl = Nc.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.4
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = Nc.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c_ = cv.mapping.curves[3]; c_.points[0].location = (0.0, 0.0); c_.points[1].location = (1.0, 1.0)
c_.points.new(0.06, 0.045); c_.points.new(0.25, 0.19); c_.points.new(0.75, 0.84); cv.mapping.update()
hs = Nc.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.1
Lk.new(hs.outputs['Image'], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.exposure = 0.35

# ================================================================== lights that travel with the action (soft face key + rim), interiors
def area(name, loc, tgt, size, energy, col, c=C_FX):
    l = OB.new(name, bpy.data.lights.new(name, 'AREA')); c.objects.link(l); l.data.size = size; l.data.energy = energy
    l.data.color = srgb(col); l.location = V(loc); l.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return l
KEYL = area('MainKey', (1.3, 0.9, 2.3), (0.1, 0, 1.55), 0.9, 45, '#FFE6CC', C_CH); KEYL.parent = GROOT
RIML = area('MainRim', (-1.2, -0.9, 2.1), (0, 0, 1.55), 0.6, 30, '#BFE4FF', C_CH); RIML.parent = GROOT
HKEY = area('HuntKey', (0.0, -1.4, 2.0), (0, 0, 1.5), 0.9, 40, '#FFE2C4', C_CH); HKEY.parent = HUNT
area('BedroomSun', (x6 + 0.5, 3.5, 2.2), (x6 - 0.2, 0.5, 0.8), 1.6, 290, '#FFF7EE', C_FX)
area('BedroomFill', (x6 + 1.2, -1.6, 2.4), (x6 - 0.3, 1.0, 0.9), 2.0, 95, '#EEF2F8')
area('DeskSun', (x7 + 0.4, 3.5, 2.2), (x7, 1.1, DT), 1.6, 280, '#FFF6EC')
area('DeskFill', (x7 - 1.2, -1.2, 2.3), (x7, 1.0, DT), 1.8, 85, '#EDF1F7')
lamp = OB.new('DeskBulb', bpy.data.lights.new('DeskBulb', 'POINT')); C_FX.objects.link(lamp); lamp.location = (x7 - 0.45, 1.45, DT + 0.38)
lamp.data.energy = 9; lamp.data.color = srgb('#FFD9A8'); lamp.data.shadow_soft_size = 0.05

# ================================================================== camera: one camera, per-shot PCHIP keys (C32 solver)
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 3000; camd.dof.use_dof = True
for wo in WIPES:
    wo.parent = cam; wo.location = (0, 0, -0.35); wo.rotation_euler = (0, 0, 0); wo.visible_shadow = False
    wo.scale = (0.5, 0.5, 1)
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=8.0, foc=None): CK[s].append((f, V(loc), V(tgt), lens, fs, V(foc) if foc is not None else V(tgt)))
def HB(rig, bone, f, off=(0, 0, 0)):
    setf(f); return (rig.matrix_world @ rig.pose.bones[bone].matrix).translation + V(off)
def MF(f, up=0.05): return HB(RIGO, P + 'Head', f, (0, 0, up))       # MAIN face
def OF(f): return HB(HUNT, 'head', f, (0, 0, 0.06))                    # hunter face
def BH(arm, f, up=0.0): return HB(arm, 'RigHead_021', f, (0, 0, up))   # bear head
# --- B1 hook: ECU of the hunter's face on the rifle stock, recoil, tilt up with the birds, whip down the barrel line
f1 = OF(1)
# director audit: the shot is SEEN: muzzle flash, light, smoke at the barrel tip (f8), recoil (f11); the camera holds face + barrel
setf(8); _rm = RIFLE.matrix_world; _lb = [V(c_) for c_ in RIFLE.bound_box]
_x = sum(c_.x for c_ in _lb) / 8; _y0 = min(c_.y for c_ in _lb); _y1 = max(c_.y for c_ in _lb); _z0 = min(c_.z for c_ in _lb); _z1 = max(c_.z for c_ in _lb)
_ends = [_rm @ V((_x, y_, _z1 - 0.12 * (_z1 - _z0))) for y_ in (_y0, _y1)]   # the barrel runs along the top of the rifle
MUZ = max(_ends, key=lambda p_: (p_ - f1).length); _bd = (MUZ - min(_ends, key=lambda p_: (p_ - f1).length)).normalized()
_fl = bpy.data.meshes.new('Flash'); _bm = bmesh.new(); bmesh.ops.create_uvsphere(_bm, u_segments=12, v_segments=8, radius=0.035); _bm.to_mesh(_fl); _bm.free()
_fl.materials.append(emit_mat('FlashM', '#FFC870', 60.0)); FLASH = OB.new('MuzzleFlash', _fl); C_FX.objects.link(FLASH); FLASH.location = MUZ + _bd * 0.05; FLASH.visible_shadow = False
for f_, s_ in ((1, 0.0), (8, 0.0), (9, 1.4), (10, 1.0), (11, 0.4), (12, 0.0)):
    FLASH.scale = (s_, s_, s_ * 2.6); FLASH.keyframe_insert('scale', frame=f_)
FLASH.rotation_euler = _bd.to_track_quat('Z', 'Y').to_euler()
_fll = bpy.data.lights.new('FlashLight', 'POINT'); _fll.color = srgb('#FFC870'); _fll.shadow_soft_size = 0.05
FLL = OB.new('FlashLight', _fll); C_FX.objects.link(FLL); FLL.location = MUZ + _bd * 0.1
for f_, e_ in ((1, 0.0), (8, 0.0), (9, 900.0), (10, 500.0), (11, 120.0), (12, 0.0)):
    _fll.energy = e_; _fll.keyframe_insert('energy', frame=f_)
M_SMOKE = bpy.data.materials.new('Smoke'); M_SMOKE.use_nodes = True; _ps = M_SMOKE.node_tree.nodes['Principled BSDF']
_ps.inputs['Base Color'].default_value = (0.8, 0.8, 0.82, 1); _ps.inputs['Alpha'].default_value = 0.45; _ps.inputs['Roughness'].default_value = 1.0
for i_ in range(5):
    _sm = bpy.data.meshes.new('Smoke'); _bm = bmesh.new(); bmesh.ops.create_icosphere(_bm, subdivisions=2, radius=0.09); _bm.to_mesh(_sm); _bm.free(); _sm.materials.append(M_SMOKE)
    so = OB.new(f'Smoke{i_}', _sm); C_FX.objects.link(so); so.visible_shadow = False
    for f_, t_ in ((9, 0.0), (40, 1.0)):
        so.location = MUZ + _bd * (0.08 + 0.12 * i_ * t_ + 0.05 * t_) + V((0.02 * i_ * t_, 0, 0.06 * t_ * (1 + i_ * 0.3)))
        s2 = (0.2 + 2.2 * t_) * (1 - 0.1 * i_); so.scale = (s2, s2, s2); so.keyframe_insert('location', frame=f_); so.keyframe_insert('scale', frame=f_)
    show_ranges(so, [(9, 40)])
_mid = (f1 + MUZ) / 2; _sd = _bd.cross(V((0, 0, 1))).normalized()
if _sd.dot(V((1, 0, 0))) < 0: _sd = -_sd
ck(1, 1, f1 + V((0.55, 0.05, 0.02)), f1 + V((0, 0.05, -0.02)), 50, 8)           # push-in on his face at the stock
ck(1, 5, f1 + V((0.50, 0.04, 0.02)), f1 + V((0, 0.05, -0.02)), 52, 8)
ck(1, 9, _mid + _sd * 1.6 + V((0, 0, 0.25)), _mid + V((0, 0, 0.02)), 34, 8)        # quick pull-out: face, barrel, the flash and smoke
ck(1, 13, _mid + _sd * 1.5 + V((0, 0, 0.28)), _mid + V((0, 0, 0.04)), 34, 8)
MOTH_C = LOGP + V((1.9, 0.8, 0.35)) + DM
# hook (measured on the posed meshes): the lying mother's body centre BC is 9.8 m from his head; the camera sits high behind
# him, just right of the head->bear line, so his cap + shoulder + rifle frame the lower left and the bear sits mid-frame above it
BC = LOGP + V((2.08, 0.2, 0.25)) + DM
_u = (BC - f1); _u.z = 0; _u.normalize(); _rt = V((_u.y, -_u.x, 0))
ck(1, 22, f1 + _rt * 0.15 - _u * 0.90 + V((0, 0, 0.35)), BC, 40, 8)
ck(1, 45, f1 + _rt * 0.20 - _u * 0.75 + V((0, 0, 0.30)), BC, 43, 8)
ck(1, 58, f1 + _rt * 0.70 + _u * 0.05 + V((0, 0, 0.45)), BC, 40, 8)      # lifts out past his right shoulder (>0.5 m clear)
ck(1, 72, H1 + V((1.9, 3.0, 1.1)) + DM, MOTH_C, 40, 8)
ck(1, 94, LOGP + V((1.2, -3.0, 1.0)) + DM, MOTH_C, 32, 8)
# --- B2 orbit round the mother (flank, still) at snow level; the cub pops up behind her
ck(2, 95, LOGP + V((1.15, -2.9, 1.0)) + DM, MOTH_C, 32, 8)
ck(2, 140, LOGP + V((3.2, -2.3, 0.95)) + DM, MOTH_C + V((0, 0.2, 0)), 34, 8)
ck(2, 172, LOGP + V((3.2, -0.7, 0.9)) + DM, MOTH_C + V((-0.1, 0.5, 0.05)), 40, 8)
cubh = BH(CUBF_ARM, 200)
ck(2, 184, cubh + V((0.6, -1.9, 0.75)), cubh, 40, 8)
ck(2, 196, cubh + V((0.35, -1.3, 0.5)), cubh, 50, 8)
ck(2, 240, cubh + V((-0.1, -1.2, 0.5)), cubh, 54, 8)
# --- B3a the hunter's guilty face (kneeling), rise with the cub in the coat, tilt to the plume
hf = OF(260)
ck(3, 241, hf + V((0.3, -0.9, -0.38)), hf, 45, 5.6)
ck(3, 300, hf + V((0.15, -0.75, -0.32)), hf, 48, 5.6)
ck(3, 330, hf + V((0.6, -1.6, 0.3)), hf + V((0, 0, -0.1)), 35, 8)
ck(3, 352, HK + V((1.4, -3.4, 1.4)), HK + V((0.4, 0.8, 0.5)), 28, 8)
ck(3, 380, HK + V((0.6, -3.6, 1.2)), HK + V((-0.6, 0.6, 0.6)), 28, 8)
ck(3, 400, HK + V((0.2, -3.2, 1.5)), V((x1 - 22, 55, 12)), 28, 8)
ck(3, 414, HK + V((0.2, -3.0, 1.6)), V((x1 - 22, 55, 16)), 30, 8)
# --- B3b platform: behind his right ear, past his profile; rack to the cub peeking from the coat (MAIN-local framings)
def WL(f, fwd, left, up): return W(f, fwd, left, up)
# client change (scene order): the hunter and the cub until the VO says "to a soldier"; MAIN is off screen until f598
ch_ = HB(CUBP_ARM, 'RigHead_021', 485)
ck(31, 415, H2 + V((0.9, -2.4, 1.5)), (OF(430) + ch_) / 2, 32, 5.6)
ck(31, 445, H2 + V((0.75, -1.85, 1.35)), (OF(445) + ch_) / 2, 36, 5.6)
ck(31, 478, ch_ + V((0.2, -1.0, 0.25)), ch_, 45, 5.6)
ck(31, 525, ch_ + V((0.3, -0.95, 0.3)), ch_, 46, 5.6)
ck(4, 526, OF(526) + V((0.8, -0.5, -0.05)), OF(526), 52, 4)
ck(4, 548, OF(548) + V((0.75, -0.6, -0.05)), OF(548), 52, 4)
ck(4, 562, NOTE_P + V((0.35, -1.1, 0.65)), NOTE_P + V((-0.15, 0.05, 0.15)), 34, 8)
ck(4, 590, NOTE_P + V((0.5, -1.05, 0.6)), NOTE_P + V((0.0, 0.05, 0.15)), 34, 8)
ck(4, 600, W(600, 0.9, -0.5, 1.25), W(600, 0.0, -0.2, 1.2), 38, 5.6)
ck(4, 615, W(615, 0.8, -0.35, 1.62), MF(615), 45, 4)
ck(4, 641, W(641, 0.75, -0.30, 1.62), MF(641), 48, 4)
# --- B5 two-shot over the crate, push to the tag as it flips, pull back to his laugh
c5 = BH(CUBP_ARM, 680); m5 = MF(680); mid5 = (c5 + m5) / 2
print('B5', c5, m5)
ck(5, 642, mid5 + V((0.1, -2.1, 0.25)), mid5, 30, 5.6)
ck(5, 676, mid5 + V((0.05, -1.6, 0.12)), mid5, 32, 5.6)
tagp = lambda f: HB(CUBP_ARM, 'RigNeck2_020', f, (0, 0, -0.05))
ck(5, 690, mid5 + V((0.15, -1.15, 0.0)), mid5 + V((-0.1, 0, -0.05)), 38, 5.6)
ck(5, 706, mid5 + V((0.05, -1.05, 0.0)), mid5 + V((-0.12, 0, -0.06)), 42, 5.6)
ck(5, 722, W(725, 0.75, -0.35, 1.25), MF(725), 45, 4)
ck(5, 743, W(743, 0.70, -0.30, 1.22), MF(743), 48, 4)
# --- B6 backward tracking in front of him; crane down to the boots and Winnie
for f in range(744, 831, 12):
    m_ = MF(f); ck(6, f, m_ + V((0.15, 1.25 - (f - 744) * 0.003, -0.1)), m_ + V((0, 0, -0.12)), 32 + (f - 744) * 0.06, 5.6)
ck(6, 838, MF(838) + V((-1.3, 1.2, -0.2)), MF(838) + V((0, 0, -0.5)), 28, 8)
for f in range(850, 895, 11):
    w_ = W(f, -1.3, 0.0, 0.0)
    ck(6, f, w_ + V((-2.0, 0.8, 0.5)), w_ + V((0.2, 0.3, 0.35)), 24, 8)
# --- B7 slide past the logo crate (readable), rack to him, crane up the hull
lcp = OB['LogoCrate'].matrix_world.translation
# director review: never the crate alone; the logo crate in the foreground, MAIN + Winnie + the boarding soldiers beyond it
ck(7, 895, lcp + V((2.4, 2.0, 0.75)), lcp + V((-3.4, -0.5, 0.7)), 24, 8)
ck(7, 940, lcp + V((2.2, 1.85, 0.8)), lcp + V((-5.0, -0.4, 0.85)), 28, 8)
ck(7, 985, lcp + V((1.8, 1.6, 0.95)), lcp + V((-7.6, -0.25, 1.15)), 40, 8)
ck(7, 1000, MF(1000) + V((0.9, 1.0, -0.1)), MF(1000), 40, 4)
ck(7, 1047, MF(1000) + V((1.5, 2.2, 0.8)), V((GANG.x + 0.1, -8.0, 3.0)), 26, 8)   # tilt to the soldiers on the gangway (no sky-only frame)
# --- B8 orbit his face to Winnie's face; rise and pull back as he stands
ck(8, 1048, MF(1055) + V((0.75, -0.6, 0.0)), MF(1055), 45, 4)
ck(8, 1075, MF(1070) + V((0.35, -0.8, -0.02)), MF(1070), 48, 4)
wyh = BH(WINY_ARM, 1095)
ck(8, 1092, wyh + V((-0.15, -0.85, 0.1)), wyh, 45, 5.6)
ck(8, 1149, wyh + V((0.6, -2.4, 1.5)), wyh + V((0.3, 0.6, 0.4)), 28, 8)
# --- B9 tilt down from the sign to the gate; arc to his face between two bars
ck(9, 1150, V((GX + 0.4, GY - 6.0, 3.0)), V((GX, GY, 3.5)), 26, 8)
ck(9, 1185, V((GX + 0.6, GY - 5.0, 1.9)), V((GX, GY + 1.0, 1.0)), 26, 8)
ck(9, 1200, V((GX - 0.7, GY - 1.2, 1.6)), MF(1205), 34, 5.6)
ck(9, 1214, MF(1215) + V((-0.6, 0.75, 0.0)), MF(1215) + V((0.03, 0, 0.02)), 58, 5.6)
ck(9, 1242, MF(1240) + V((-0.5, 0.8, 0.02)), MF(1240) + V((0.03, 0, 0.02)), 62, 5.6)
# --- B10 push between the hats to Winnie; whip to his face; orbit across the nuzzle; pull back to reveal the visitors
wz = BH(WINZ_ARM, 1290)
ck(10, 1243, V((GX + 0.2, -3.9, 1.65)), wz, 30, 8)
ck(10, 1298, V((GX + 0.1, -2.9, 1.55)), wz, 35, 8)
mid10 = (MF(1374) + BH(WINZ_ARM, 1374)) / 2
ck(10, 1312, mid10 + V((-1.9, -0.35, 0.05)), mid10, 34, 5.6)
ck(10, 1345, mid10 + V((-1.45, -0.55, 0.0)), mid10, 40, 5.6)
ck(10, 1400, mid10 + V((-1.2, -0.9, -0.05)), mid10 + V((0, 0, -0.04)), 40, 5.6)
ck(10, 1425, mid10 + V((-1.5, -1.3, 0.05)), MF(1425), 36, 5.6)
ck(10, 1482, V((GX + 0.3, -4.8, 2.1)), V((GX, 0.0, 1.1)), 26, 8)
# --- B11 inside the enclosure, from behind the boy (his back only): aim at the boy, focus on Winnie's head (the boy soft)
def KIDP(f): return HB(KIDR, 'head', f, (0, 0, -0.05))
_FA = math.degrees(math.atan2(_hd.y, _hd.x))
for f, da, rad, lens in ((1483, 75, 2.5, 30), (1540, 62, 2.3, 32), (1600, 48, 2.1, 35), (1660, 36, 2.0, 38), (1720, 52, 2.1, 36)):   # orbit + push on his face
    setf(f); p_ = WINR.matrix_world.translation.copy()
    ck(11, f, p_ + V((rad * math.cos(r(_FA + da)), rad * math.sin(r(_FA + da)), 1.38)), KIDP(f), lens, 4.0, KIDP(f))
for f, da, lens in ((1768, 80, 38), (1795, 42, 42), (1820, 34, 46), (1845, 30, 48)):
    setf(f); p_ = WINR.matrix_world.translation.copy()
    ck(11, f, p_ + V((2.1 * math.cos(r(_FA + da)), 2.1 * math.sin(r(_FA + da)), 1.4)), KIDP(f), lens, 4.0, KIDP(f))
# --- B12 bedroom: from the window down to behind him; focus on the drawing and on the teddy's head over his shoulder (the boy soft)
KB = V((x6 + 1.0, 0.35, 0.0)); DRW = V((x6 + 2.19, 0.35, 1.3))
setf(2005); tagw = TAG6.matrix_world.translation.copy(); tedw = TB6.matrix_world.translation.copy()
KHD = lambda f: HB(KIDB, 'head', f)
ck(12, 1846, V((x6 - 0.6, -1.2, 2.1)), V((x6 - 0.1, 2.1, 1.9)), 26, 8)
ck(12, 1866, KB + V((-0.45, -1.9, 1.25)), KB + V((0.5, 0.0, 0.95)), 28, 4, KHD(1866))      # wide: Christopher, his teddy, his bear drawing
ck(12, 1900, KB + V((-0.05, -1.45, 1.1)), KHD(1900), 36, 2.8, KHD(1900))                  # push in: his face, looking at the drawing
ck(12, 1950, KB + V((0.2, -1.05, 1.02)), KHD(1950), 45, 2.8, KHD(1950))                    # close: fascinated
ck(12, 1990, KB + V((0.1, -0.9, 0.92)), tagw + V((0, 0, 0.06)), 45, 2.8, tagw)            # the tag: Edward struck out, Winnie written
ck(12, 2040, KB + V((0.15, -0.95, 1.0)), (KHD(2040) + tagw) / 2, 42, 2.8, KHD(2040))
ck(12, 2090, KB + V((0.45, -1.15, 1.08)), KHD(2090), 40, 2.8, KHD(2090))                    # "his own teddy bear": the hug
ck(12, 2157, KB + V((0.55, -1.6, 1.12)), KHD(2157) + V((0.12, 0, -0.12)), 32, 3.2, KHD(2157))   # pull back: Christopher with his drawing (never an empty corner)
# --- B13 over his right shoulder-side onto the page and the hands; push to the nib; pan along the line; arc to the teddy
FHD = lambda f: HB(FATH, 'head', f, (0, 0.04, 0.02))
ck(13, 2158, V((x7 + 1.3, 1.5, 1.15)), FHD(2158), 32, 4, FHD(2158))          # the father at his desk, front three-quarter (his face)
ck(13, 2216, V((x7 + 1.05, 1.62, 1.1)), FHD(2216), 38, 3.2, FHD(2216))      # "father"
ck(13, 2250, V((x7 + 0.9, 1.7, 1.08)), (FHD(2250) + PAGE_C) / 2, 38, 4, FHD(2250))
ck(13, 2262, PAGE_C + V((0.45, 0.28, 0.34)), PAGE_C + V((0.06, -0.08, 0.04)), 40, 4)   # "stories": a short insert of pen and page (< 1.5 s)
ck(13, 2300, PAGE_C + V((0.4, 0.32, 0.3)), PAGE_C + V((0.1, -0.08, 0.04)), 42, 4)
ck(13, 2322, V((x7 + 0.85, 1.72, 1.08)), FHD(2322), 42, 3.2, FHD(2322))        # back to his face as he looks up ("Christopher and his bear")
ck(13, 2391, V((x7 + 1.25, 1.25, 1.15)), V((x7 + 0.58, 1.74, DT + 0.14)), 34, 4)   # to the teddy on the desk
# --- B14 rise with the fluttering pages, arc down to the page (ghost), push onto the underlined "Winnie" and the stamp
WN = PAGE_C + V((0.05, 0.20, 0.0))
PCN = PAGE_C + V((0.05, 0.12, 0.0))
ck(14, 2392, PCN + V((0.55, -0.3, 0.45)), PCN + V((0.1, -0.02, 0.1)), 32, 8)
ck(14, 2440, PCN + V((-0.38, -0.36, 0.42)), PCN + V((0, 0, 0.06)), 36, 8)
ck(14, 2499, PCN + V((-0.42, 0.08, 0.36)), PCN + V((0, 0, 0.04)), 38, 8)
# ending: Christopher (from behind, soft) hugging his teddy, slow push onto the teddy's face over his shoulder
# the boy faces camera here: per the child rule he stays SOFT (focus on his bear drawing on the wall, f/1.8)
ck(141, 2500, KB + V((0.25, -1.65, 1.15)), KHD(2500) + V((0, 0, -0.12)), 34, 4, KHD(2500))   # ending: Christopher hugging his bear, push in to his face
ck(141, 2575, KB + V((0.2, -1.35, 1.1)), KHD(2575) + V((0, 0, -0.08)), 38, 3.2, KHD(2575))
ck(141, 2649, KB + V((0.15, -1.08, 1.05)), KHD(2649) + V((0, 0, -0.05)), 44, 2.8, KHD(2649))
ck(141, 2710, KB + V((0.05, -0.92, 1.02)), KHD(2710) + V((0, 0, -0.04)), 48, 2.8, KHD(2710))   # the push continues to the last frame
ck(141, FEND, KB + V((-0.05, -0.85, 1.0)), KHD(FEND) + V((0, 0, -0.03)), 50, 2.8, KHD(FEND))

def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        if not ks: continue
        fr = [k[0] for k in ks]
        if len(fr) == 1: fr, ks = [fr[0], fr[0] + 1], [ks[0], ks[0]]
        chs = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]
        cts = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
        cfd = pchip(fr, [(k[5] - k[1]).length for k in ks])
        for f in range(a, b + 1):
            loc = V([c(f) for c in chs]); tgt = V([c(f) for c in cts])
            e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            if prev is not None: e.make_compatible(prev)
            prev = e
            cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.1, cfd(f)); camd.dof.aperture_fstop = max(2.0, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)
# rings face the camera and follow their subject
for o, fn in RINGS:
    tt = o.constraints.new('TRACK_TO'); tt.target = cam; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    a, b = None, None
for o, fn in RINGS:
    pass
setf(191); RINGS[0][0].location = bone_w(CUBF_ARM, 'RigHead_021', 191) + V((0, 0, 0.02))
for f in range(191, 237, 6):
    RINGS[0][0].location = bone_w(CUBF_ARM, 'RigHead_021', f) + V((0, 0, 0.02)); RINGS[0][0].keyframe_insert('location', frame=f)
for f in range(1776, 1813, 6):
    RINGS[1][0].location = HB(KIDR, 'chest', f); RINGS[1][0].keyframe_insert('location', frame=f)

# ================================================================== render settings (final) + VO
rr_ = sc.render
rr_.resolution_x, rr_.resolution_y, rr_.resolution_percentage = 1080, 1920, 100
rr_.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
rr_.use_persistent_data = True
rr_.use_simplify = True; sc.cycles.texture_limit_render = '2048'; rr_.simplify_subdivision_render = 2
rr_.use_motion_blur = False
rr_.image_settings.file_format = 'PNG'; rr_.image_settings.color_mode = 'RGB'
rr_.filepath = '//render/RealWinnie_####.png'
vl.layer_collection.children['LIB'].exclude = True
if not sc.sequence_editor: sc.sequence_editor_create()
try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
except Exception: sc.sequence_editor.sequences.new_sound('VO', VO, 1, 1)
# display-space S-curve (view transform curve mapping, applied after the AgX look): the style-gate contrast lift.
# The preview assembly applies the identical curve: ffmpeg curves=all='0/0 0.2/0.17 0.5/0.53 0.8/0.86 1/1'.
# director rule (Dec 24): aqua, cloud-free sky. Camera rays above the horizon see a clean aqua gradient; lighting and
# reflections still come from the set HDRIs (unchanged light), below the horizon the HDRI ground stays (windows keep their view).
_w = bpy.context.scene.world; _N = _w.node_tree.nodes; _L = _w.node_tree.links
_bg = _N['Background']; _out = [n for n in _N if n.type == 'OUTPUT_WORLD'][0]
_tc = _N.new('ShaderNodeTexCoord'); _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Generated'], _sp.inputs[0])
_zr = _N.new('ShaderNodeMapRange'); _zr.inputs['From Min'].default_value = 0.0; _zr.inputs['From Max'].default_value = 0.65; _L.new(_sp.outputs['Z'], _zr.inputs['Value'])
_gc = _N.new('ShaderNodeMix'); _gc.data_type = 'RGBA'; _gc.inputs[6].default_value = (*srgb('#C8F6F2'), 1); _gc.inputs[7].default_value = (*srgb('#14C3DE'), 1)
_L.new(_zr.outputs['Result'], _gc.inputs['Factor'])
_ab = _N.new('ShaderNodeBackground'); _ab.name = 'AquaSky'; _L.new(_gc.outputs[2], _ab.inputs['Color']); _ab.inputs['Strength'].default_value = 1.15
_hz = _N.new('ShaderNodeMapRange'); _hz.inputs['From Min'].default_value = -0.09; _hz.inputs['From Max'].default_value = -0.03; _L.new(_sp.outputs['Z'], _hz.inputs['Value'])
_lp = _N.new('ShaderNodeLightPath'); _mf = _N.new('ShaderNodeMath'); _mf.operation = 'MULTIPLY'
_L.new(_lp.outputs['Is Camera Ray'], _mf.inputs[0]); _L.new(_hz.outputs['Result'], _mf.inputs[1])
_ms = _N.new('ShaderNodeMixShader'); _L.new(_mf.outputs[0], _ms.inputs[0]); _L.new(_bg.outputs[0], _ms.inputs[1]); _L.new(_ab.outputs[0], _ms.inputs[2])
_L.new(_ms.outputs[0], _out.inputs['Surface'])
vs_ = bpy.context.scene.view_settings; vs_.use_curve_mapping = True
cm_ = vs_.curve_mapping; c3_ = cm_.curves[3]
while len(c3_.points) > 2: c3_.points.remove(c3_.points[1])
c3_.points[0].location = (0.0, 0.0); c3_.points[1].location = (1.0, 1.0)
for _x, _y in ((0.2, 0.17), (0.5, 0.53), (0.8, 0.86)): c3_.points.new(_x, _y)
cm_.update()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
