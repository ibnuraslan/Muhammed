"""Shared helpers: scene reset, render settings, materials, primitives, lights, cameras, flat 2D shadows."""
import os, sys, math, random
import bpy
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
FPS = 12
RES = (int(os.environ.get("ANIMATIC_W", "854")), int(os.environ.get("ANIMATIC_H", "480")))
SAMPLES = int(os.environ.get("ANIMATIC_SAMPLES", "6"))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import characters
    characters._LOADED.clear()
    sc = bpy.context.scene
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    e = sc.eevee
    e.taa_render_samples = SAMPLES
    for k, v in (("use_raytracing", False), ("use_shadows", True), ("shadow_ray_count", 1), ("shadow_step_count", 2),
                 ("use_gtao", True), ("volumetric_tile_size", "4"), ("volumetric_samples", 32),
                 ("volumetric_end", 120.0), ("volumetric_light_clamp", 0.0), ("use_volumetric_shadows", False), ("bokeh_max_size", 6.0)):
        try:
            setattr(e, k, v)
        except Exception:
            pass
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in
                                                         sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    random.seed(1)
    return sc


# ----------------------------------------------------------------------------- materials
_MATS = {}


def mat(name, color, emit=0.0, rough=0.85, alpha=1.0, emit_color=None, metal=0.0):
    key = (name, tuple(color), emit, alpha)
    if key in _MATS and _MATS[key].name in bpy.data.materials:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_color or color)[:3], 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    _MATS[key] = m
    return m


def emit_mat(name, color, strength=3.0):
    """pure emission (glowing lanterns, windows, signs, sky)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color[:3], 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


BLACK = None


def black():
    global BLACK
    if BLACK is None or BLACK.name not in bpy.data.materials:
        BLACK = emit_mat("shadow_black", (0, 0, 0), 0.0)
    return BLACK


def gradient_mat(name, top, bottom, strength=1.0, axis="Z"):
    """emissive vertical gradient for painted backdrops (uses generated coords of the plane)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom[:3], 1)
    ramp.color_ramp.elements[1].color = (*top[:3], 1)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = strength
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Y" if axis == "Y" else "Z" if axis == "Z" else "X"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def window_mat(name, wall, lit, scale=6.0, lit_strength=2.5, frac=0.45, seed=0):
    """facade: dark wall with a grid of small, randomly lit windows. World-space, so windows keep a constant
    size on any box; the brick texture runs on (x+y, z) so walls facing X or Y both get a grid.
    scale is ignored (kept for call compatibility): windows ~1.1 m apart."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*wall[:3], 1)
    b.inputs["Roughness"].default_value = 0.9
    geo = N.new("ShaderNodeNewGeometry")
    sp = N.new("ShaderNodeSeparateXYZ")
    add = N.new("ShaderNodeMath"); add.operation = "ADD"
    cb = N.new("ShaderNodeCombineXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nt.links.new(sp.outputs[0], add.inputs[0]); nt.links.new(sp.outputs[1], add.inputs[1])
    off = N.new("ShaderNodeMath"); off.operation = "ADD"; off.inputs[1].default_value = seed * 3.7
    nt.links.new(add.outputs[0], off.inputs[0])
    nt.links.new(off.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[2], cb.inputs[1])
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.45
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 1.1
    br.inputs["Row Height"].default_value = 1.6
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (0, 0, 0, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Bias"].default_value = 1 - 2 * frac
    nt.links.new(cb.outputs[0], br.inputs["Vector"])
    # threshold so each window is either on or off
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    bw = N.new("ShaderNodeRGBToBW")
    nt.links.new(br.outputs["Color"], bw.inputs[0]); nt.links.new(bw.outputs[0], gt.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = lit_strength
    nt.links.new(gt.outputs[0], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (*lit[:3], 1)
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


# ----------------------------------------------------------------------------- primitives
def _link(ob, m=None):
    if m is not None:
        ob.data.materials.clear(); ob.data.materials.append(m)
    return ob


def box(loc, size, m=None, rot=(0, 0, 0), name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    ob = bpy.context.object; ob.name = name
    ob.scale = size
    return _link(ob, m)


def cyl(loc, r, h, m=None, rot=(0, 0, 0), verts=16, name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc,
                                        rotation=[math.radians(a) for a in rot])
    ob = bpy.context.object; ob.name = name
    bpy.ops.object.shade_smooth()
    return _link(ob, m)


def sphere(loc, r, m=None, name="sph", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    ob = bpy.context.object; ob.name = name; ob.scale = scale
    bpy.ops.object.shade_smooth()
    return _link(ob, m)


def torus(loc, R, r, m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc,
                                     rotation=[math.radians(a) for a in rot], major_segments=32, minor_segments=8)
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    return _link(ob, m)


def plane(loc, size, m=None, rot=(0, 0, 0), name="plane"):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    ob = bpy.context.object; ob.name = name
    ob.scale = (size[0], size[1], 1)
    return _link(ob, m)


def text(body, loc, size, m, rot=(90, 0, 0), extrude=0.0, align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=[math.radians(a) for a in rot])
    ob = bpy.context.object
    ob.data.body = body; ob.data.size = size; ob.data.extrude = extrude
    ob.data.align_x = align; ob.data.align_y = "CENTER"
    ob.data.materials.append(m)
    return ob


def figure(loc, h=1.7, m=None, rot=0, seated=False):
    """very simple stand-in person (diners / far extras)."""
    body_h = h * (0.45 if seated else 0.8)
    b = cyl((loc[0], loc[1], loc[2] + body_h / 2), h * 0.13, body_h, m, verts=10)
    sphere((loc[0], loc[1], loc[2] + body_h + h * 0.1), h * 0.09, m)
    return b


# ----------------------------------------------------------------------------- lights / world
DEFAULT_FOG = [0.0]   # sets raise this; shots can override with world(..., fog=)


def world(color, strength=1.0, fog=None, fog_color=None, aniso=0.55):
    """background + volumetric haze (atmosphere in every shot). fog=None -> DEFAULT_FOG; fog<=0 -> none."""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color[:3], 1); bg.inputs[1].default_value = strength
    fog = DEFAULT_FOG[0] if fog is None else fog
    if fog > 0:
        nt = w.node_tree
        v = nt.nodes.new("ShaderNodeVolumePrincipled")
        v.inputs["Density"].default_value = fog
        v.inputs["Anisotropy"].default_value = aniso
        v.inputs["Color"].default_value = (*(fog_color or (0.6, 0.6, 0.7))[:3], 1)
        nt.links.new(v.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    return w


def fog_box(loc, size, density=0.08, color=(0.6, 0.65, 0.8), name="fogbox"):
    """local volume (low-lying mist, light shafts, steam)."""
    ob = box(loc, size, None, name=name)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color[:3], 1)
    v.inputs["Anisotropy"].default_value = 0.4
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def light(kind, loc, color, energy, target=None, size=0.5, spot=45, rot=None, shadow=True):
    ld = bpy.data.lights.new("L", kind)
    ld.color = color[:3]; ld.energy = energy
    if kind in ("AREA",):
        ld.size = size
    if kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    if kind == "SPOT":
        ld.spot_size = math.radians(spot); ld.spot_blend = 0.5
    ld.use_shadow = shadow
    ob = bpy.data.objects.new("L", ld); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    elif rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


# ----------------------------------------------------------------------------- camera
def camera(loc, target, lens, end_loc=None, end_target=None, frames=24, roll=0.0, shake=0.0, ease=True,
           end_lens=None, whip=None):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 600
    cd.sensor_width = 36
    cam = bpy.data.objects.new("cam", cd); bpy.context.scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new("cam_tgt", None); bpy.context.scene.collection.objects.link(tgt)
    tgt.location = target
    cam.location = loc
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if abs(roll) > 0:
        cam.rotation_mode = "XYZ"
        c2 = cam.constraints.new("TRANSFORM")  # not needed; roll via delta
        cam.constraints.remove(c2)
        cam.delta_rotation_euler = (0, 0, math.radians(roll))
    bpy.context.scene.camera = cam
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, max(1, frames)
    if end_loc is not None or end_target is not None or end_lens is not None:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER" if ease else "LINEAR"
        cam.keyframe_insert("location", frame=1); tgt.keyframe_insert("location", frame=1)
        cd.keyframe_insert("lens", frame=1)
        if end_loc is not None:
            cam.location = end_loc
        if end_target is not None:
            tgt.location = end_target
        if end_lens is not None:
            cd.lens = end_lens
        cam.keyframe_insert("location", frame=frames); tgt.keyframe_insert("location", frame=frames)
        cd.keyframe_insert("lens", frame=frames)
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    if shake > 0:  # handheld: jitter the target on twos
        rnd = random.Random(7)
        base = [Vector(tgt.location)]
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
        for f in range(1, frames + 1, 2):
            bpy.context.scene.frame_set(f)
            p = Vector(tgt.location)
            j = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * shake
            cam.delta_location = j * 0.5
            cam.keyframe_insert("delta_location", frame=f)
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
        bpy.context.scene.frame_set(1)
    return cam


def look(cam_loc, target):
    """helper so shot code can reason about direction."""
    return (Vector(target) - Vector(cam_loc)).normalized()


# ----------------------------------------------------------------------------- 2D flat shadows
def flat_shadow(src_obj, wall_point, wall_normal, light_dir=None, stretch=(1, 1), name="shadow", edge=None,
                offset=(0, 0, 0)):
    """Flat black copy of src_obj's evaluated mesh, projected onto a wall plane.
    light_dir: direction light travels (towards wall). Default = -wall_normal (orthographic).
    stretch: (horizontal, vertical) extra scale about the foot point on the wall (giant distorted shadows).
    edge: amber edge colour -> a slightly bigger emissive copy just behind."""
    import numpy as np
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = src_obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    M = src_obj.matrix_world
    n = Vector(wall_normal).normalized()
    P0 = Vector(wall_point)
    L = Vector(light_dir).normalized() if light_dir else -n
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    Mn = np.array(M)
    w = co @ Mn[:3, :3].T + Mn[:3, 3]
    nn = np.array(n); p0 = np.array(P0); Ln = np.array(L)
    t = ((p0 - w) @ nn) / (Ln @ nn)
    proj = w + t[:, None] * Ln + nn * 0.004
    # stretch about the lowest projected point
    up = np.array((0, 0, 1.0)); hz = np.cross(nn, up)
    if np.linalg.norm(hz) < 1e-6:
        hz = np.array((1.0, 0, 0)); up = np.cross(hz, nn)
    hz /= np.linalg.norm(hz)
    base = proj[np.argmin(proj @ up)]
    rel = proj - base
    a, b = rel @ hz, rel @ up
    rest = rel - a[:, None] * hz - b[:, None] * up
    proj = base + a[:, None] * hz * stretch[0] + b[:, None] * up * stretch[1] + rest + np.array(offset)
    me.vertices.foreach_set("co", proj.astype(np.float32).ravel()); me.update()
    me.materials.clear(); me.materials.append(black())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    if edge is not None:
        e = ob.copy(); e.data = me.copy(); bpy.context.scene.collection.objects.link(e)
        cen = proj.mean(0)
        co2 = cen + (proj - cen) * 1.035 - nn * 0.002
        e.data.vertices.foreach_set("co", co2.astype(np.float32).ravel()); e.data.update()
        e.data.materials.clear(); e.data.materials.append(emit_mat("edge", edge, 2.0))
        e.visible_shadow = False
        ob["edge"] = e.name
    return ob


def hide_keys(ob, visible_frames, total):
    """keyframe hide_render so ob is visible only in [a,b] frame range(s)."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    for f in range(1, total + 1):
        vis = any(a <= f <= b for a, b in visible_frames)
        prev = None
    states = []
    for f in range(1, total + 1):
        vis = any(a <= f <= b for a, b in visible_frames)
        if not states or states[-1][1] != vis:
            states.append((f, vis))
    for f, vis in states:
        ob.hide_render = not vis
        ob.keyframe_insert("hide_render", frame=f)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


def key_loc(ob, frames_locs):
    for f, l in frames_locs:
        ob.location = l
        ob.keyframe_insert("location", frame=f)


def key_rot(ob, frames_rots):
    for f, r in frames_rots:
        ob.rotation_euler = [math.radians(a) for a in r]
        ob.keyframe_insert("rotation_euler", frame=f)


def rain(center, size=(12, 12), n=250, h=6, m=None):
    """rain streaks as thin stretched planes (static; reads as atmosphere)."""
    import numpy as np
    rnd = np.random.default_rng(3)
    bm = bpy.data.meshes.new("rain")
    verts, faces = [], []
    for i in range(n):
        x = center[0] + rnd.uniform(-size[0] / 2, size[0] / 2)
        y = center[1] + rnd.uniform(-size[1] / 2, size[1] / 2)
        z = center[2] + rnd.uniform(0, h)
        l = rnd.uniform(0.15, 0.35)
        k = len(verts)
        verts += [(x, y, z), (x + 0.006, y, z), (x + 0.006, y + 0.003, z - l), (x, y + 0.003, z - l)]
        faces.append((k, k + 1, k + 2, k + 3))
    bm.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("rain", bm); bpy.context.scene.collection.objects.link(ob)
    bm.materials.append(m or mat("rain", (0.7, 0.75, 0.85), emit=0.6, alpha=0.35))
    ob.visible_shadow = False
    return ob
