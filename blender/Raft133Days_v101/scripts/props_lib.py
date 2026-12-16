# Prop helpers: hand-contact points from the evaluated rig, per-frame baking, procedural lines/spring.
import bpy, math
from mathutils import Vector, Matrix

def PB(rig, n):
    return rig.pose.bones[n]

def bone_w(rig, n, tail=False):
    pb = rig.pose.bones[n]; return rig.matrix_world @ (pb.tail if tail else pb.head)

def hand_axes(rig, s):
    """world matrix of the wrist bone (Y = to knuckles, Z = palm normal)."""
    return rig.matrix_world @ rig.pose.bones["wrist." + s].matrix

def fist_center(rig, s):
    kn = bone_w(rig, "finger2-1." + s); tip = bone_w(rig, "finger2-2." + s, True)
    M = hand_axes(rig, s); pn = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    return (kn + tip) * 0.5 + pn * 0.004

def pinch_point(rig, s):
    th = bone_w(rig, "finger1-2." + s, True); ix = bone_w(rig, "finger2-2." + s, True)
    return (th + ix) * 0.5

def body_fast(on):
    """switch the 210k-vert body skinning off while baking (only bones are needed)."""
    b = bpy.data.objects.get("Leo.body")
    if b:
        for m in b.modifiers: m.show_viewport = on

def key_matrix(o, f, M):
    o.matrix_world = M
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    if abs(o.scale.x - 1) > 1e-6 or True: o.keyframe_insert("scale", frame=f)

def bake(frames, fn):
    """fn(f) is called after frame_set(f) and should key things."""
    for f in frames:
        bpy.context.scene.frame_set(f); fn(f)

def make_poly_curve(name, n, radius, mat=None, col=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(n - 1)
    cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); (col or bpy.context.scene.collection).objects.link(o)
    if mat: cu.materials.append(mat)
    return o

def key_curve_points(o, f, pts):
    sp = o.data.splines[0]
    for p, v in zip(sp.points, pts):
        p.co = (v.x, v.y, v.z, 1.0); p.keyframe_insert("co", frame=f)

def mat_simple(name, col, rough=0.4, metal=0.0, emit=None, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    P = m.node_tree.nodes["Principled BSDF"]
    P.inputs["Base Color"].default_value = col; P.inputs["Roughness"].default_value = rough
    P.inputs["Metallic"].default_value = metal; P.inputs["Specular IOR Level"].default_value = spec
    if emit:
        P.inputs["Emission Color"].default_value = emit[0]; P.inputs["Emission Strength"].default_value = emit[1]
    return m

def sag_points(a, b, n, sag):
    out = []
    for i in range(n):
        t = i / (n - 1); p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t); out.append(p)
    return out

def _has_hide_key(o):
    ad = o.animation_data
    if not ad or not ad.action: return False
    for cb in ad.action.layers[0].strips[0].channelbags:
        for fc in cb.fcurves:
            if fc.data_path == "hide_render": return True
    return False

def hide_key(o, f, hidden):
    for x in [o] + list(o.children_recursive):
        if f > 1 and not _has_hide_key(x):   # seed the opposite state at frame 1, else one key hides it all film
            x.hide_render = x.hide_viewport = (not hidden)
            x.keyframe_insert("hide_render", frame=1); x.keyframe_insert("hide_viewport", frame=1)
        x.hide_render = hidden; x.hide_viewport = hidden
        x.keyframe_insert("hide_render", frame=f); x.keyframe_insert("hide_viewport", frame=f)
