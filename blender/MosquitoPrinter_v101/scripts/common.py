"""Shared helpers for the C26 MosquitoPrinter_v101 build."""
import bpy, mathutils, math, os
from mathutils import Vector, Matrix

ASSETS = os.environ.get("C26_ASSETS", "/tmp/claude-0/s/020913436764/scratchpad/assets")
BRAND = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "brand")


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def link(ob, c):
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    c.objects.link(ob)
    return ob


def bbox(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def import_glb(path, name, c, size=None, axis=2, loc=(0, 0, 0), rotz=0.0, decimate=None):
    """Import a GLB under an empty root. size: target extent along `axis`. Bottom-centre goes to loc."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        link(o, c)
    # bake all world transforms, then parent to root
    for o in new:
        if o.type != 'MESH':
            continue
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in [o for o in new if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    meshes = [o for o in meshes if o.name in bpy.data.objects]
    if decimate:
        for o in meshes:
            if len(o.data.vertices) > 2000:
                m = o.modifiers.new("dec", 'DECIMATE'); m.ratio = decimate
                bpy.context.view_layer.objects.active = o
                with bpy.context.temp_override(object=o, active_object=o):
                    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.update()
    mn, mx = bbox(meshes)
    s = 1.0 if size is None else size / (mx[axis] - mn[axis])
    ctr = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in meshes:
        o.matrix_world = Matrix.Translation(-ctr) @ o.matrix_world
        o.matrix_world = Matrix.Scale(s, 4) @ o.matrix_world
        o.parent = root
    root.location = loc
    root.rotation_euler.z = rotz
    bpy.context.view_layer.update()
    return root, meshes


def mat(name, color, rough=0.4, metal=0.0, spec=0.5, emit=None, emit_str=0.0, sss=0.0, coat=0.0, alpha=1.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = color if len(color) == 4 else color + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["IOR"].default_value = ior
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if emit is not None:
        b.inputs["Emission Color"].default_value = emit if len(emit) == 4 else emit + (1,)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def assign(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def pbr_mat(name, tex_dir, tid, scale=1.0, tint=None, rough_mul=1.0):
    """Poly Haven texture set -> material (box-projected object coords)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def tex(suffix, non_color=False):
        for f in os.listdir(tex_dir):
            if f.startswith(tid + "_" + suffix):
                t = N.new("ShaderNodeTexImage")
                t.image = bpy.data.images.load(os.path.join(tex_dir, f), check_existing=True)
                if non_color:
                    t.image.colorspace_settings.name = "Non-Color"
                t.projection = 'BOX'; t.projection_blend = 0.3
                L.new(mp.outputs["Vector"], t.inputs["Vector"])
                return t
    d = tex("diff")
    if tint is not None:
        mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1.0
        L.new(d.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = tint
        L.new(mix.outputs[2], b.inputs["Base Color"])
    else:
        L.new(d.outputs["Color"], b.inputs["Base Color"])
    r = tex("rough", True)
    if r:
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        L.new(r.outputs["Color"], mm.inputs[0]); L.new(mm.outputs[0], b.inputs["Roughness"])
    n = tex("nor_gl", True)
    if n:
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.6
        L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def key_vis(ob, ranges, frame_end=4000):
    """Visible only inside [(f0,f1),...]; keys hide_render and hide_viewport together."""
    def setk(f, hidden):
        ob.hide_render = hidden; ob.hide_viewport = hidden
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
    setk(0, True)
    for a, b in ranges:
        setk(a, False); setk(b + 1, True)
    if ob.animation_data and ob.animation_data.action:
        for fc in iter_fcurves(ob):
            if fc.data_path in ("hide_render", "hide_viewport"):
                for k in fc.keyframe_points:
                    k.interpolation = 'CONSTANT'


def iter_fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
    except Exception:
        pass
    return out


def set_interp(ob, interp='BEZIER', handle=None):
    for fc in iter_fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = interp
            if handle:
                k.handle_left_type = handle; k.handle_right_type = handle
