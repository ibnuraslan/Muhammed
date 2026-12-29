"""Characters for LoadedGloves v201: MAIN (the father, cast rig from C27 + C32 hair/skin fix) and the supporting cast
(YOUNG = son, SECOND = cheater, OLDER = trainer; rigged here by autorig.py: Mixamo-named skeleton, MAIN's bone rolls).
IK arms with keyable targets, FK pose keys (local euler degrees on the rest pose), MAIN face beats + blinks, gloves Child Of hand bones."""
import bpy, math, os
from mathutils import Vector, Euler, Quaternion, Matrix
from hlib import *

P = 'mixamorig:'
V = Vector

def append_char(blend, cname, target_coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == cname]
    c = bpy.data.collections[cname]; target_coll.children.link(c)
    rig = [o for o in c.objects if o.type == 'ARMATURE'][0]
    body = [o for o in c.objects if o.name.endswith('_Body')][0]
    root = bpy.data.objects.new(cname + '_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    off = rig.location.copy(); rig.parent = root; rig.location = off
    return root, rig, body

def main_look():
    import hairfix
    hairfix.apply()
    m = bpy.data.materials['Main_Shirt']
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)

def skin_look(body, sss=0.15):
    """supporting cast: one Tripo PBR material; add a little SSS + sheen, keep the texture colours (no grade shift)."""
    for m in body.data.materials:
        p = m.node_tree.nodes.get('Principled BSDF')
        if not p: continue
        p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        p.inputs['Subsurface Scale'].default_value = 0.006
        for l in list(m.node_tree.links):
            if l.to_node == p and l.to_socket.name == 'Metallic': m.node_tree.links.remove(l)
        p.inputs['Metallic'].default_value = 0.0

def recolour_region(body, src_hex, dst_hex, tol=0.18, name='Recol'):
    """hue-targeted recolour of the base texture (e.g. SECOND's bright-red hoodie -> maroon)."""
    m = body.data.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    src = p.inputs['Base Color'].links[0].from_socket
    hsv = N.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L.new(src, hsv.inputs[0])
    import colorsys
    r, g, b = [int(src_hex.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]; h0, s0, v0 = colorsys.rgb_to_hsv(r, g, b)
    # hue distance (wrapped) < tol and saturation > 0.35 -> mask
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; L.new(hsv.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = h0
    wr = N.new('ShaderNodeMath'); wr.operation = 'PINGPONG'; L.new(sub.outputs[0], wr.inputs[0]); wr.inputs[1].default_value = 0.5
    mk = N.new('ShaderNodeMapRange'); L.new(wr.outputs[0], mk.inputs['Value']); mk.inputs['From Min'].default_value = tol
    mk.inputs['From Max'].default_value = tol * 0.6
    sk = N.new('ShaderNodeMapRange'); L.new(hsv.outputs[1], sk.inputs['Value']); sk.inputs['From Min'].default_value = 0.62; sk.inputs['From Max'].default_value = 0.72   # skin is sat 0.5-0.6
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(mk.outputs['Result'], mm.inputs[0]); L.new(sk.outputs['Result'], mm.inputs[1])
    # keep the original value (folds), new hue/sat
    r2, g2, b2 = [int(dst_hex.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]; h1, s1, v1 = colorsys.rgb_to_hsv(r2, g2, b2)
    cmb = N.new('ShaderNodeCombineColor'); cmb.mode = 'HSV'; cmb.inputs[0].default_value = h1; cmb.inputs[1].default_value = s1
    vm = N.new('ShaderNodeMath'); vm.operation = 'MULTIPLY'; L.new(hsv.outputs[2], vm.inputs[0]); vm.inputs[1].default_value = v1 / max(0.05, v0)
    L.new(vm.outputs[0], cmb.inputs[2])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mm.outputs[0], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(cmb.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], p.inputs['Base Color'])

def root_keys(root, keys, interp='CONSTANT'):
    """(frame, x, y, z, yaw_deg); yaw 0 = facing +X (rest of every rig), 90 = facing +Y."""
    for f, x, y, z, yaw in keys:
        root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = interp

def add_ik(rig, coll_, tag):
    T = {}
    for s, S in (('R', 'Right'), ('L', 'Left')):
        for pb_ in (rig.pose.bones[P + S + 'ForeArm'], rig.pose.bones[P + S + 'Hand']):
            for c in list(pb_.constraints):
                if c.name in ('IK', 'HandRot'): pb_.constraints.remove(c)
        tgt = bpy.data.objects.new(tag + '_IK_' + s, None); tgt.empty_display_type = 'ARROWS'; tgt.empty_display_size = 0.05; coll_.objects.link(tgt)
        pole = bpy.data.objects.new(tag + '_Pole_' + s, None); pole.empty_display_size = 0.05; coll_.objects.link(pole)
        fa = rig.pose.bones[P + S + 'ForeArm']
        ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
        ik.pole_angle = math.radians(0); ik.use_tail = True; ik.influence = 0.0
        hb = rig.pose.bones[P + S + 'Hand']
        cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
        T[s] = (tgt, pole, ik, cr)
    return T

def key_ik(T, side, f, loc, rot_euler_deg, pole, infl=1.0, rot_infl=None):
    tgt, po, ik, cr = T[side]
    tgt.location = loc; tgt.rotation_euler = Euler([math.radians(a) for a in rot_euler_deg], 'XYZ'); po.location = pole
    tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f)
    cr.influence = infl if rot_infl is None else rot_infl; cr.keyframe_insert('influence', frame=f)

def key_pose(rig, f, pose):
    """pose: {bone: (x, y, z) local euler degrees}. Spine/neck/head: +x = bend forward, +y = turn left, +z = tilt;
    UpLeg: +x = hip flexion (leg forward); Leg: -x = knee bend; Foot: +x = toe down."""
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

def key_hips(rig, f, dz=0.0, dx=0.0):
    """hip translation in rig space (pose location of the Hips bone is in bone space: Y up-ish); we key in armature space."""
    pb = rig.pose.bones[P + 'Hips']
    m = rig.data.bones[P + 'Hips'].matrix_local.to_3x3().inverted()
    pb.location = m @ V((dx, 0, dz)); pb.keyframe_insert('location', frame=f)

FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
def grip(rig, f, side, preset):
    S = 'Right' if side == 'R' else 'Left'
    c = {'relaxed': (12, 14, 10, 8, (10, 5, 5)),
         'fist': (80, 95, 70, 85, (25, 30, 25)),
         'wrap': (55, 60, 40, 55, (35, 20, 15)),           # wrapping round a big round object (the glove)
         'squeeze': (68, 72, 50, 66, (40, 25, 20)),
         'flat': (4, 4, 2, 2, (5, 0, 0)),
         'point': (0, 0, 0, 75, (20, 20, 10))}[preset]
    base, mid, tip, others, th = c
    for k, fn in enumerate(FINGERS):
        a = (base, mid, tip)
        if preset == 'point' and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            bn = P + S + 'Hand' + fn + str(j + 1)
            if bn not in rig.pose.bones: continue
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (3 if preset == 'flat' else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for j in range(3):
        bn = P + S + 'HandThumb' + str(j + 1)
        if bn not in rig.pose.bones: continue
        pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {},
    'tense': {'brows_down': 0.35, 'vis_M': 0.3, 'frown': 0.2},
    'flinch': {'brows_sad': 0.7, 'eyes_wide': 0.3, 'vis_E': 0.35, 'frown': 0.3},
    'worried': {'brows_sad': 0.8, 'brows_up': 0.3, 'frown': 0.35, 'vis_M': 0.2},
    'suspicious': {'brows_down': 0.9, 'brows_angry': 0.4, 'smile_R': 0.15, 'vis_M': 0.35},
    'squint': {'brows_down': 1.1, 'brows_angry': 0.55, 'frown': 0.25, 'vis_M': 0.4},
    'alarm': {'eyes_wide': 0.8, 'brows_up': 0.9, 'vis_O': 0.45, 'surprised': 0.4},
    'angry': {'angry': 0.95, 'brows_angry': 0.6, 'vis_E': 0.3},
    'shout': {'angry': 0.7, 'vis_A': 0.8, 'brows_angry': 0.7},
    'determined': {'brows_down': 0.6, 'stubborn': 0.7, 'frown': 0.2},
    'wrong': {'brows_up': 0.6, 'brows_sad': 0.3, 'frown': 0.7, 'eyes_wide': 0.35},
    'shocked': {'surprised': 1.2, 'eyes_wide': 0.7, 'brows_up': 0.5},
    'grim': {'frown': 0.8, 'brows_down': 0.5, 'vis_M': 0.4},
    'sad': {'sad': 0.6, 'brows_sad': 0.6, 'frown': 0.15},
    'grief': {'sad': 0.75, 'brows_sad': 0.7, 'regret': 0.2},
    'tender': {'sad': 0.35, 'brows_sad': 0.45, 'smile': 0.15},
    'vindicated': {'stubborn': 0.6, 'brows_down': 0.3, 'smile_L': 0.3},
}
def face_beats(body, beats, f_end):
    kb = body.data.shape_keys.key_blocks
    cur = {k: 0.0 for k in FACE_KEYS}
    def key_all(f, vals):
        for k in FACE_KEYS:
            if k in kb:
                kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
    key_all(1, cur)
    for f, name, ramp in sorted(beats):
        key_all(f, cur)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        key_all(f + ramp, new); cur = new
    key_all(f_end, cur)

def blinks(body, frames):
    kb = body.data.shape_keys.key_blocks
    for f in frames:
        for k in ('blink_L', 'blink_R'):
            for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

# ---------------- boxing gloves (Sketchfab "Boxing Gloves - Right/Left Handed" by Gohar.Munir, CC-BY), restyled leather
def load_glove(glb, name, coll_, hexc, length=0.30, hue_shift=0.0, sat_mul=1.0, val_mul=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    # keep the highest-detail variant: the meshes whose world y-centre is the largest
    def yc(o): return sum((o.matrix_world @ V(c)).y for c in o.bound_box) / 8
    ymax = max(yc(o) for o in new if o.type == 'MESH')
    keep = [o for o in new if o.type == 'MESH' and abs(yc(o) - ymax) < 0.3 * abs(ymax) + 1e-6]
    for o in new:
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in keep:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; link_to(o, coll_); o.select_set(True)
    bpy.context.view_layer.objects.active = keep[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(keep) > 1: bpy.ops.object.join()
    g = bpy.context.view_layer.objects.active; g.name = name; g.rotation_mode = 'XYZ'
    me = g.data
    import numpy as np
    co = np.array([v.co[:] for v in me.vertices]); mn = co.min(0); mx = co.max(0)
    s = length / (mx[2] - mn[2])
    c = (mn + mx) / 2
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation((-c[0], -c[1], -mn[2])))   # cuff opening at z=0, fist toward +z
    for p in me.polygons: p.use_smooth = True
    # leather: keep the model's palm/cuff texture layout, multiply the red parts toward hexc, glossy coat, fine grain bump
    m = me.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links; pr = N['Principled BSDF']
    if pr.inputs['Base Color'].links:
        src = pr.inputs['Base Color'].links[0].from_socket
        hsv = N.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L.new(src, hsv.inputs[0])
        sm = N.new('ShaderNodeMapRange'); L.new(hsv.outputs[1], sm.inputs['Value']); sm.inputs['From Min'].default_value = 0.25; sm.inputs['From Max'].default_value = 0.5
        vv = N.new('ShaderNodeMath'); vv.operation = 'MULTIPLY'; L.new(hsv.outputs[2], vv.inputs[0]); vv.inputs[1].default_value = 1.25 * val_mul
        col_ = N.new('ShaderNodeMix'); col_.data_type = 'RGBA'; col_.blend_type = 'MULTIPLY'; col_.inputs['Factor'].default_value = 1.0
        col_.inputs[6].default_value = (*srgb(hexc), 1); cv_ = N.new('ShaderNodeCombineColor'); L.new(vv.outputs[0], cv_.inputs[0]); L.new(vv.outputs[0], cv_.inputs[1]); L.new(vv.outputs[0], cv_.inputs[2])
        L.new(cv_.outputs[0], col_.inputs[7])
        mx_ = N.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; L.new(sm.outputs['Result'], mx_.inputs['Factor']); L.new(src, mx_.inputs[6]); L.new(col_.outputs[2], mx_.inputs[7])
        L.new(mx_.outputs[2], pr.inputs['Base Color'])
    else:
        pr.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    pr.inputs['Roughness'].default_value = 0.32; pr.inputs['Coat Weight'].default_value = 0.3; pr.inputs['Coat Roughness'].default_value = 0.18
    for l in list(L):
        if l.to_node == pr and l.to_socket.name in ('Roughness', 'Metallic'): L.remove(l)
    pr.inputs['Metallic'].default_value = 0.0
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 4
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.035; L.new(nz.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], pr.inputs['Normal'])
    m.name = name + '_Leather'
    return g

def glove_on(glove, rig, side, rot=(0, 0, 0), off=(0, -0.10, 0)):
    """Child Of the hand bone with no gap: the glove cuff sits over the wrist, the fist round the fingers."""
    S = 'Right' if side == 'R' else 'Left'
    glove.parent = rig; glove.parent_type = 'BONE'; glove.parent_bone = P + S + 'Hand'
    b = rig.data.bones[P + S + 'Hand']
    # bone-parent space: origin at the bone TAIL, Y along the bone. Glove +Z (cuff->fist) -> bone +Y
    base = Euler((math.radians(-90), 0, 0), 'XYZ').to_matrix().to_4x4()
    R = Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4()
    glove.matrix_parent_inverse = Matrix.Identity(4)
    glove.matrix_basis = Matrix.Translation(V((0, -b.length, 0)) + V(off)) @ R @ base
