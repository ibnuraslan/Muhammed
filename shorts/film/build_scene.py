"""THE LAST CROSSING - original animated short, built entirely in Blender (bpy).

Run:  python3 build_scene.py [--test] [--frames A-B] [--out DIR]
Renders a 9:16 full-frame toon-shaded film at 12 fps ("on twos").
Mouth movement is driven by the dialogue audio in ../film/lines/*.wav.
"""
import argparse
import math
import os
import sys
import wave
import struct

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 12

# ---------------------------------------------------------------- timeline
# (shot, start_s, end_s)
SHOTS = [
    ("wide", 0.0, 3.5),
    ("trav_mcu", 3.5, 6.5),
    ("ferry_cu", 6.5, 13.0),
    ("coin", 13.0, 15.5),
    ("ferry_cu2", 15.5, 20.0),
    ("trav_ecu", 20.0, 23.0),
    ("ferry_ms", 23.0, 26.0),
    ("boat_wide", 26.0, 31.0),
]
# dialogue: (file, speaker, start_s)
LINES = [
    ("l1", "trav", 4.0),
    ("l2", "ferry", 7.0),
    ("l3", "trav", 14.0),
    ("l4", "ferry", 16.0),
    ("l5", "trav", 20.4),
    ("l6", "ferry", 23.8),
]
END_S = SHOTS[-1][2]


def f(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def toon(name, base, shadow, hi=None, rim=(1.0, 0.62, 0.35), rim_amt=0.35, paint=0.08, emit=0.0):
    """Painterly cel material: 3 hard light bands + warm rim + paint noise."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    diff = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    ramp = n.new("ShaderNodeValToRGB")
    hi = hi or tuple(min(1, c * 1.25 + 0.05) for c in base)
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = 0.38
    cr.elements[1].color = (*base, 1)
    e = cr.elements.new(0.78)
    e.color = (*hi, 1)
    l.new(diff.outputs[0], s2r.inputs[0])
    l.new(s2r.outputs["Color"], ramp.inputs[0])
    # painterly breakup
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    mixp = n.new("ShaderNodeMix")
    mixp.data_type = "RGBA"
    mixp.blend_type = "OVERLAY"
    mixp.inputs["Factor"].default_value = paint
    l.new(ramp.outputs["Color"], mixp.inputs["A"])
    l.new(noise.outputs["Color"], mixp.inputs["B"])
    # rim light
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    rr = n.new("ShaderNodeValToRGB")
    rr.color_ramp.interpolation = "CONSTANT"
    rr.color_ramp.elements[0].color = (0, 0, 0, 1)
    rr.color_ramp.elements[1].position = 0.72
    rr.color_ramp.elements[1].color = (*rim, 1)
    l.new(lw.outputs["Facing"], rr.inputs[0])
    # rim only where lit
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    l.new(rr.outputs["Color"], mul.inputs["A"])
    l.new(s2r.outputs["Color"], mul.inputs["B"])
    add = n.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["Factor"].default_value = rim_amt
    l.new(mixp.outputs["Result"], add.inputs["A"])
    l.new(mul.outputs["Result"], add.inputs["B"])
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    l.new(add.outputs["Result"], em.inputs["Color"])
    if emit:
        em.inputs["Strength"].default_value = emit
    l.new(em.outputs[0], out.inputs[0])
    return m


def flat(name, color, strength=1.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


def obj_add(kind, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, smooth=True, parent=None, **kw):
    ops = {
        "sphere": lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, **kw),
        "ico": lambda: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, **kw),
        "cube": lambda: bpy.ops.mesh.primitive_cube_add(**kw),
        "cyl": lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=32, **kw),
        "cone": lambda: bpy.ops.mesh.primitive_cone_add(vertices=32, **kw),
        "plane": lambda: bpy.ops.mesh.primitive_plane_add(**kw),
        "torus": lambda: bpy.ops.mesh.primitive_torus_add(**kw),
    }
    ops[kind]()
    o = bpy.context.active_object
    o.name = name
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = scale
    if mat:
        o.data.materials.append(mat)
    if smooth and kind not in ("cube", "plane"):
        bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def key(o, path, frame, value, interp="BEZIER"):
    setattr(o, path, value) if not isinstance(value, (list, tuple)) else setattr(o, path, value)
    o.keyframe_insert(data_path=path, frame=frame)
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(kp.co[0]) == frame:
                        kp.interpolation = interp


def _fcurves(ad):
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])) >= 0:
        try:
            return list(act.fcurves)
        except Exception:
            pass
    # Blender 4.4+/5.x layered actions
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def envelope(path):
    """RMS per film frame of a wav -> list of 0..1."""
    w = wave.open(path)
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    data = w.readframes(n)
    w.close()
    fmt = {2: "h", 4: "i"}[sw]
    samples = struct.unpack("<%d%s" % (n * ch, fmt), data)[::ch]
    step = sr // FPS
    env = []
    for i in range(0, len(samples), step):
        chunk = samples[i:i + step]
        if not chunk:
            break
        env.append(math.sqrt(sum(s * s for s in chunk) / len(chunk)))
    peak = max(env) or 1
    return [min(1, e / peak * 1.3) for e in env]


# ---------------------------------------------------------------- palette
SKIN_F = (0.78, 0.52, 0.36)       # ferryman, weathered
SKIN_T = (0.86, 0.66, 0.54)       # traveller
SHADOW_SKIN = (0.32, 0.16, 0.14)
TEAL_SH = (0.03, 0.10, 0.12)


def build_world():
    w = bpy.data.worlds.new("Dusk")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.95, 0.38, 0.12, 1)    # horizon glow
    cr.elements[1].position = 0.35
    cr.elements[1].color = (0.05, 0.13, 0.17, 1)   # teal dusk
    e = cr.elements.new(0.12)
    e.color = (0.55, 0.22, 0.16, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = 0.0
    mp.inputs["From Max"].default_value = 0.55
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])


def build_environment():
    water = toon("Water", (0.06, 0.20, 0.22), (0.02, 0.06, 0.08), hi=(0.85, 0.45, 0.22), rim=(1, 0.5, 0.2), rim_amt=0.0, paint=0.25)
    obj_add("plane", "River", loc=(0, 30, -0.6), scale=(80, 80, 1), mat=water)
    # sun-glitter streak on the water
    glit = flat("Glitter", (1.0, 0.55, 0.22), 2.2)
    for i in range(26):
        y = 8 + i * 2.3
        w_ = 0.3 + i * 0.12
        obj_add("plane", f"glint{i}", loc=((i % 3 - 1) * 0.4 + 4, y, -0.58), scale=(w_, 0.05 + i * 0.004, 1), mat=glit)
    # setting sun
    obj_add("sphere", "Sun", loc=(18, 95, 4.5), scale=(5, 5, 5), mat=flat("SunM", (1.0, 0.62, 0.30), 6.0))
    # far bank: layered hills fading into haze
    for layer, (y, col, n) in enumerate([(70, (0.20, 0.13, 0.15), 6), (52, (0.11, 0.10, 0.13), 7), (38, (0.05, 0.07, 0.09), 8)]):
        hm = flat(f"Hill{layer}", col)
        for i in range(n):
            x = -40 + i * (80 / (n - 1)) + (i * 7 % 5)
            obj_add("sphere", f"hill{layer}_{i}", loc=(x, y, -2), scale=(9 + (i * 3 % 5), 4, 3 + (i * 5 % 4) + layer), mat=hm)
        # pines on the nearest layers
        if layer >= 1:
            for i in range(22):
                x = -38 + i * 3.6 + (i * 13 % 3)
                h = 2.5 + (i * 7 % 5) * 0.6
                obj_add("cone", f"pine{layer}_{i}", loc=(x, y - 4, -0.6 + h / 2 + (i % 4) * 0.4),
                        scale=(0.9, 0.9, h / 2), mat=hm, smooth=False)
    # mist banks (transparent emissive planes)
    for i, (y, z, a) in enumerate([(24, 0.2, 0.25), (34, 0.6, 0.35), (46, 1.0, 0.45), (60, 1.6, 0.5)]):
        o = obj_add("plane", f"mist{i}", loc=(0, y, z), rot=(90, 0, 0), scale=(60, 2.2, 1),
                    mat=flat(f"MistM{i}", (0.75, 0.40, 0.28), 0.7, alpha=a))

    # ---- dock
    wood = toon("Wood", (0.38, 0.22, 0.12), (0.08, 0.05, 0.05), paint=0.18)
    wood_dark = toon("WoodDark", (0.22, 0.13, 0.08), (0.05, 0.03, 0.03), paint=0.2)
    for i in range(14):
        obj_add("cube", f"plank{i}", loc=(0, -6 + i * 0.52, 0), rot=(0, 0, (i * 37 % 5 - 2) * 0.6),
                scale=(1.6, 0.24, 0.06), mat=wood)
    for x in (-1.5, 1.5):
        for y in (-5.5, -2, 1.2):
            obj_add("cyl", f"post{x}{y}", loc=(x, y, -0.6), scale=(0.13, 0.13, 1.0), mat=wood_dark)
    # mooring post + lantern
    obj_add("cyl", "lantern_post", loc=(1.4, 0.9, 0.9), scale=(0.09, 0.09, 0.95), mat=wood_dark)
    obj_add("cube", "lantern_arm", loc=(1.15, 0.9, 1.8), scale=(0.3, 0.04, 0.04), mat=wood_dark)
    lant_glow = flat("LanternGlow", (1.0, 0.62, 0.25), 6.0)
    obj_add("cyl", "lantern", loc=(0.9, 0.9, 1.55), scale=(0.14, 0.14, 0.2), mat=lant_glow)
    obj_add("cone", "lantern_cap", loc=(0.9, 0.9, 1.8), scale=(0.2, 0.2, 0.08), mat=wood_dark)
    bpy.ops.object.light_add(type="POINT", location=(0.9, 0.7, 1.5))
    L = bpy.context.active_object
    L.name = "LanternLight"
    L.data.energy = 260
    L.data.color = (1.0, 0.55, 0.22)
    L.data.shadow_soft_size = 0.2

    # ---- boat (lofted hull)
    boat = build_boat(wood, wood_dark)
    return boat


def build_boat(wood, wood_dark):
    import bmesh
    me = bpy.data.meshes.new("Hull")
    bm = bmesh.new()
    rings = []
    L, segs = 4.2, 14
    for i in range(segs + 1):
        t = i / segs
        y = (t - 0.5) * L
        w = math.sin(math.pi * t) ** 0.6 * 0.75 + 0.02
        d = math.sin(math.pi * t) ** 0.5 * 0.45 + 0.05
        lift = (abs(t - 0.5) * 2) ** 3 * 0.35
        ring = []
        for a in range(9):
            ang = math.pi * a / 8
            ring.append(bm.verts.new((math.cos(ang) * w, y, -math.sin(ang) * d + lift)))
        rings.append(ring)
    for i in range(segs):
        for a in range(8):
            bm.faces.new((rings[i][a], rings[i + 1][a], rings[i + 1][a + 1], rings[i][a + 1]))
    bm.to_mesh(me)
    bm.free()
    boat = bpy.data.objects.new("Boat", me)
    bpy.context.collection.objects.link(boat)
    me.materials.append(wood)
    sol = boat.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.05
    for p in me.polygons:
        p.use_smooth = True
    boat.location = (2.9, -1.0, -0.45)
    seat = obj_add("cube", "seat", loc=(0, 0.4, 0.05), scale=(0.65, 0.12, 0.03), mat=wood_dark, parent=boat)
    seat2 = obj_add("cube", "seat2", loc=(0, -0.9, 0.05), scale=(0.6, 0.12, 0.03), mat=wood_dark, parent=boat)
    # bow lantern
    obj_add("cyl", "bowpost", loc=(0, 2.0, 0.6), scale=(0.04, 0.04, 0.45), mat=wood_dark, parent=boat)
    obj_add("cyl", "bowlantern", loc=(0, 2.0, 1.05), scale=(0.09, 0.09, 0.12), mat=flat("BowGlow", (1, 0.6, 0.25), 6), parent=boat)
    bpy.ops.object.light_add(type="POINT", location=(0, 2.0, 1.0))
    bl = bpy.context.active_object
    bl.parent = boat
    bl.data.energy = 90
    bl.data.color = (1.0, 0.55, 0.22)
    return boat


# ---------------------------------------------------------------- characters
def eye(name, loc, parent, iris, size=0.055):
    white = toon(name + "W", (0.92, 0.88, 0.80), (0.45, 0.40, 0.40), rim_amt=0.0, paint=0.0)
    e = obj_add("sphere", name, loc=loc, scale=(size, size * 0.55, size * 0.85), mat=white, parent=parent)
    ir = obj_add("sphere", name + "I", loc=(0, -0.62, 0.05), scale=(0.55, 0.5, 0.6),
                 mat=flat(name + "IM", iris), parent=e)
    obj_add("sphere", name + "P", loc=(0, -0.28, 0), scale=(0.5, 0.5, 0.5), mat=flat(name + "PM", (0.01, 0.01, 0.01)), parent=ir)
    obj_add("sphere", name + "S", loc=(0.25, -0.5, 0.35), scale=(0.18, 0.18, 0.18), mat=flat(name + "SM", (1, 0.9, 0.8), 2), parent=ir)
    return e


def build_ferryman():
    root = empty("Ferryman", loc=(-0.7, 1.6, 0.06))
    robe = toon("FRobe", (0.42, 0.24, 0.12), (0.09, 0.05, 0.05), paint=0.15)
    sash = toon("FSash", (0.10, 0.22, 0.24), TEAL_SH)
    skin = toon("FSkin", SKIN_F, SHADOW_SKIN, paint=0.06)
    hair = toon("FHair", (0.78, 0.76, 0.72), (0.25, 0.25, 0.28), paint=0.1)
    straw = toon("Straw", (0.72, 0.52, 0.26), (0.16, 0.10, 0.06), paint=0.3)
    # seated body: torso + legs over dock edge
    torso = obj_add("cyl", "f_torso", loc=(0, 0, 0.55), scale=(0.36, 0.28, 0.42), mat=robe, parent=root)
    obj_add("cone", "f_robe_low", loc=(0, 0.05, 0.22), scale=(0.5, 0.45, 0.25), mat=robe, parent=root)
    obj_add("torus", "f_sash", loc=(0, 0, 0.42), scale=(0.37, 0.3, 0.5), mat=sash, parent=root,
            major_radius=1.0, minor_radius=0.12)
    for s in (-1, 1):
        obj_add("cyl", f"f_thigh{s}", loc=(0.16 * s, -0.3, 0.15), rot=(90, 0, 0), scale=(0.13, 0.13, 0.3), mat=robe, parent=root)
        obj_add("cyl", f"f_shin{s}", loc=(0.16 * s, -0.6, -0.2), scale=(0.11, 0.11, 0.33), mat=robe, parent=root)
        obj_add("sphere", f"f_foot{s}", loc=(0.16 * s, -0.68, -0.55), scale=(0.1, 0.17, 0.07), mat=wood_like(), parent=root)
    # arms resting, one holding the pole
    for s in (-1, 1):
        obj_add("cyl", f"f_arm{s}", loc=(0.42 * s, -0.12, 0.55), rot=(35, 0, 12 * s), scale=(0.11, 0.11, 0.33), mat=robe, parent=root)
        obj_add("sphere", f"f_hand{s}", loc=(0.45 * s, -0.36, 0.3), scale=(0.08, 0.09, 0.1), mat=skin, parent=root)
    pole = obj_add("cyl", "f_pole", loc=(0.48, -0.4, 1.1), rot=(-8, 6, 0), scale=(0.03, 0.03, 1.9), mat=wood_like(dark=True), parent=root)
    # head group (pivot at neck) so he can turn & nod
    head = empty("f_head", loc=(0, 0, 0.98), parent=root)
    obj_add("cyl", "f_neck", loc=(0, 0, 0.02), scale=(0.1, 0.1, 0.08), mat=skin, parent=head)
    obj_add("sphere", "f_skull", loc=(0, 0, 0.26), scale=(0.22, 0.23, 0.27), mat=skin, parent=head)
    obj_add("sphere", "f_nose", loc=(0, -0.22, 0.24), scale=(0.055, 0.07, 0.07), mat=skin, parent=head)
    for s in (-1, 1):
        obj_add("sphere", f"f_ear{s}", loc=(0.22 * s, 0, 0.26), scale=(0.04, 0.06, 0.08), mat=skin, parent=head)
        eye(f"f_eye{s}", (0.08 * s, -0.195, 0.31), head, (0.20, 0.14, 0.08), size=0.03)
        obj_add("cube", f"f_brow{s}", loc=(0.085 * s, -0.215, 0.345), rot=(0, -14 * s, 0), scale=(0.06, 0.02, 0.014), mat=hair, parent=head)
        obj_add("cone", f"f_mous{s}", loc=(0.07 * s, -0.215, 0.165), rot=(0, 75 * s, 0), scale=(0.035, 0.03, 0.09), mat=hair, parent=head)
    obj_add("cone", "f_beard", loc=(0, -0.13, 0.0), rot=(195, 0, 0), scale=(0.17, 0.12, 0.2), mat=hair, parent=head)
    mouth = obj_add("sphere", "f_mouth", loc=(0, -0.205, 0.125), scale=(0.05, 0.02, 0.012), mat=flat("FMouth", (0.12, 0.03, 0.03)), parent=head)
    # wide flat straw hat (original design: shallow dome + broad flat brim)
    hat = empty("f_hat", loc=(0, 0, 0.46), parent=head)
    obj_add("cyl", "f_brim", loc=(0, 0, 0), scale=(0.62, 0.62, 0.015), mat=straw, parent=hat)
    obj_add("sphere", "f_crown", loc=(0, 0, 0.02), scale=(0.24, 0.24, 0.16), mat=straw, parent=hat)
    obj_add("torus", "f_band", loc=(0, 0, 0.05), scale=(0.245, 0.245, 0.4), mat=sash, parent=hat, major_radius=1.0, minor_radius=0.08)
    hat.rotation_euler = (math.radians(-8), 0, 0)
    return root, head, mouth, [o for o in bpy.data.objects if o.name.startswith("f_eye") and len(o.name) == 7]


_wood_cache = {}


def wood_like(dark=False):
    k = "d" if dark else "l"
    if k not in _wood_cache:
        _wood_cache[k] = toon("Prop" + k, (0.18, 0.11, 0.07) if dark else (0.30, 0.18, 0.10), (0.04, 0.02, 0.02))
    return _wood_cache[k]


def build_traveller():
    root = empty("Traveller", loc=(0.2, -3.6, 0.06))
    root.rotation_euler = (0, 0, math.pi)
    cloak = toon("TCloak", (0.50, 0.08, 0.08), (0.10, 0.02, 0.04), hi=(0.80, 0.18, 0.12), paint=0.15)
    inner = toon("TInner", (0.12, 0.10, 0.12), (0.03, 0.02, 0.04))
    skin = toon("TSkin", SKIN_T, SHADOW_SKIN, paint=0.05)
    hairm = toon("THair", (0.05, 0.04, 0.05), (0.01, 0.01, 0.02), hi=(0.25, 0.20, 0.22), paint=0.05)
    wrap = toon("TWrap", (0.80, 0.72, 0.58), (0.25, 0.20, 0.18), paint=0.25)
    obj_add("cone", "t_cloak", loc=(0, 0, 0.85), scale=(0.55, 0.45, 0.85), mat=cloak, parent=root)
    obj_add("cyl", "t_chest", loc=(0, 0, 1.35), scale=(0.25, 0.2, 0.3), mat=inner, parent=root)
    for s in (-1, 1):
        obj_add("sphere", f"t_shoulder{s}", loc=(0.27 * s, 0, 1.5), scale=(0.17, 0.17, 0.15), mat=cloak, parent=root)
    # wrapped long bundle across the back
    bundle = obj_add("cyl", "t_bundle", loc=(0.05, 0.3, 1.25), rot=(0, 28, 0), scale=(0.06, 0.06, 0.8), mat=wrap, parent=root)
    for i in range(5):
        obj_add("torus", f"t_tie{i}", loc=(0, 0, -0.7 + i * 0.35), scale=(1.1, 1.1, 1), mat=cloak, parent=bundle,
                major_radius=1.0, minor_radius=0.15)
    hand = obj_add("sphere", "t_hand", loc=(0.22, -0.32, 1.05), scale=(0.07, 0.08, 0.09), mat=skin, parent=root)
    coin = obj_add("cyl", "t_coin", loc=(0.0, -0.0, 0.0), rot=(90, 0, 0), scale=(0.05, 0.05, 0.008),
                   mat=toon("Gold", (1.0, 0.72, 0.20), (0.35, 0.18, 0.04), hi=(1, 0.95, 0.6), rim=(1, 0.9, 0.5), rim_amt=0.6, paint=0.0))
    head = empty("t_head", loc=(0, 0, 1.62), parent=root)
    obj_add("cyl", "t_neck", loc=(0, 0, 0.05), scale=(0.08, 0.08, 0.1), mat=skin, parent=head)
    obj_add("sphere", "t_face", loc=(0, 0, 0.26), scale=(0.18, 0.19, 0.24), mat=skin, parent=head)
    obj_add("sphere", "t_jaw", loc=(0, -0.04, 0.15), scale=(0.13, 0.14, 0.12), mat=skin, parent=head)
    obj_add("cone", "t_nose", loc=(0, -0.2, 0.25), rot=(-80, 0, 0), scale=(0.03, 0.03, 0.05), mat=skin, parent=head)
    for s in (-1, 1):
        eye(f"t_eye{s}", (0.07 * s, -0.165, 0.3), head, (0.85, 0.50, 0.10), size=0.032)
        obj_add("cube", f"t_brow{s}", loc=(0.08 * s, -0.175, 0.365), rot=(0, 10 * s, 0), scale=(0.055, 0.015, 0.012), mat=hairm, parent=head)
    # scar across left cheek
    obj_add("cube", "t_scar", loc=(-0.1, -0.165, 0.2), rot=(0, 55, 20), scale=(0.07, 0.006, 0.006), mat=flat("Scar", (0.45, 0.10, 0.10)), parent=head)
    # hair framing the face
    for s in (-1, 1):
        obj_add("cone", f"t_lock{s}", loc=(0.15 * s, -0.08, 0.2), rot=(10, 8 * s, 0), scale=(0.07, 0.05, 0.22), mat=hairm, parent=head)
    obj_add("sphere", "t_hairtop", loc=(0, 0.02, 0.36), scale=(0.19, 0.2, 0.14), mat=hairm, parent=head)
    mouth = obj_add("sphere", "t_mouth", loc=(0, -0.175, 0.13), scale=(0.035, 0.015, 0.008), mat=flat("TMouth", (0.35, 0.10, 0.10)), parent=head)
    # deep hood
    hood = obj_add("sphere", "t_hood", loc=(0, 0.06, 0.3), scale=(0.27, 0.3, 0.34), mat=cloak, parent=head)
    cut = obj_add("cube", "t_hoodcut", loc=(0, -0.42, 0.25), rot=(18, 0, 0), scale=(0.2, 0.3, 0.26), parent=head)
    cut.hide_render = True
    cut.display_type = "WIRE"
    b = hood.modifiers.new("cut", "BOOLEAN")
    b.object = cut
    b.operation = "DIFFERENCE"
    sol = hood.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = -0.03
    return root, head, mouth, hand, coin


# ---------------------------------------------------------------- animation
def blink(eyes, frames):
    for e in eyes:
        base = tuple(e.scale)
        for fr in frames:
            key(e, "scale", fr - 1, base)
            key(e, "scale", fr, (base[0], base[1], base[2] * 0.12))
            key(e, "scale", fr + 1, base)


def lipsync(mouth, line, start_s, open_amt):
    env = envelope(os.path.join(HERE, "lines", line + ".wav"))
    base = tuple(mouth.scale)
    key(mouth, "scale", f(start_s) - 1, base, "CONSTANT")
    for i, v in enumerate(env):
        z = base[2] * (1 + v * open_amt)
        key(mouth, "scale", f(start_s) + i, (base[0] * (1 - 0.25 * v), base[1], z), "CONSTANT")
    key(mouth, "scale", f(start_s) + len(env), base, "CONSTANT")


def camera(name, lens, loc, look, focus, fstop=2.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.focus_object = focus
    cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(c)
    c.location = loc
    tgt = empty(name + "_tgt", loc=look)
    tc = c.constraints.new("TRACK_TO")
    tc.target = tgt
    return c, tgt


def animate(ferry, trav, boat):
    froot, fhead, fmouth, feyes = ferry
    troot, thead, tmouth, thand, coin = trav
    sc = bpy.context.scene
    feyes = [bpy.data.objects[n] for n in ("f_eye-1", "f_eye1")]
    teyes = [bpy.data.objects[n] for n in ("t_eye-1", "t_eye1")]

    # traveller walks in along the dock during the wide shot
    key(troot, "location", f(0.0), (0.2, -6.5, 0.06))
    key(troot, "location", f(3.2), (0.2, -1.2, 0.06))
    for i in range(0, 8):  # walking bob
        t = i * 0.4
        key(troot, "rotation_euler", f(t), (0, math.radians(3 if i % 2 else -3), math.pi))
    key(troot, "rotation_euler", f(3.3), (0, 0, math.pi))
    # ferryman turns his head toward her when she speaks
    key(fhead, "rotation_euler", f(0), (math.radians(4), 0, math.radians(55)))
    key(fhead, "rotation_euler", f(3.0), (math.radians(4), 0, math.radians(55)))
    key(fhead, "rotation_euler", f(4.6), (math.radians(-3), 0, math.radians(-30)))
    key(fhead, "rotation_euler", f(12.5), (math.radians(-2), 0, math.radians(-35)))
    key(fhead, "rotation_euler", f(14.2), (math.radians(14), 0, math.radians(-20)))   # looks down at the coin
    key(fhead, "rotation_euler", f(16.0), (math.radians(-4), 0, math.radians(-35)))
    key(fhead, "rotation_euler", f(23.3), (math.radians(-4), 0, math.radians(-35)))
    key(fhead, "rotation_euler", f(24.0), (math.radians(12), 0, math.radians(-30)))  # nod
    key(fhead, "rotation_euler", f(24.6), (math.radians(-3), 0, math.radians(-30)))
    # face the ferryman's body toward her a bit later
    key(froot, "rotation_euler", f(0), (0, 0, math.radians(35)))
    # he stands up at "Get in the boat"
    key(froot, "location", f(24.6), (-0.7, 1.6, 0.06))
    key(froot, "location", f(25.6), (-0.7, 1.6, 0.36))
    # traveller head: slight tilt/defiance
    key(thead, "rotation_euler", f(3.5), (0, 0, 0))
    key(thead, "rotation_euler", f(20.0), (math.radians(-6), 0, math.radians(6)))
    key(thead, "rotation_euler", f(22.5), (math.radians(4), 0, math.radians(-4)))

    # coin: she flicks it, it lands and rolls on the planks
    coin.parent = None
    key(coin, "location", f(13.0), (0.25, -0.9, 1.3))
    key(coin, "location", f(13.4), (0.3, -0.3, 1.9))
    key(coin, "location", f(13.8), (0.35, 0.2, 0.08))
    key(coin, "location", f(14.0), (0.36, 0.3, 0.22))
    key(coin, "location", f(14.2), (0.37, 0.4, 0.08))
    key(coin, "location", f(15.0), (0.40, 0.7, 0.08))
    key(coin, "rotation_euler", f(13.0), (math.radians(90), 0, 0))
    key(coin, "rotation_euler", f(13.8), (math.radians(90 + 900), 0, 0))
    key(coin, "rotation_euler", f(14.2), (math.radians(1080), 0, math.radians(30)))
    key(coin, "rotation_euler", f(15.0), (math.radians(1080 - 85), 0, math.radians(60)))
    coin.location = (0.25, -0.9, 1.3)
    key(coin, "location", f(0), (0.25, -0.9, -5))  # hidden before the throw
    key(coin, "location", f(12.9), (0.25, -0.9, -5), "CONSTANT")

    # boat bobbing all the time, then leaves in the last shot
    for i in range(0, int(END_S * 2) + 1):
        t = i / 2
        key(boat, "rotation_euler", f(t), (math.radians(1.5 * math.sin(i * 1.3)), math.radians(2 * math.sin(i * 0.9)), 0))
    key(boat, "location", f(26.0), (2.9, -1.0, -0.45))
    key(boat, "location", f(31.0), (3.6, 12.0, -0.45))
    # put both characters in the boat for the last shot
    key(troot, "location", f(25.9), (0.2, -1.2, 0.06), "CONSTANT")
    key(troot, "location", f(26.0), (0, 0, 0), "CONSTANT")
    key(froot, "location", f(25.9), (-0.7, 1.6, 0.36), "CONSTANT")
    key(froot, "location", f(26.0), (0, 0, 0), "CONSTANT")

    # blinks and lip sync
    blink(feyes, [f(t) for t in (2.0, 9.2, 13.6, 18.7, 25.0)])
    blink(teyes, [f(t) for t in (5.8, 11.0, 15.2, 21.9)])
    for line, who, t in LINES:
        lipsync(fmouth if who == "ferry" else tmouth, line, t, 5.0 if who == "ferry" else 6.0)

    # last shot: parent both into the boat via child-of constraints
    for r, off in ((troot, (0, -1.1, 0.25)), (froot, (0, 1.0, 0.2))):
        c = r.constraints.new("CHILD_OF")
        c.target = boat
        c.use_rotation_x = c.use_rotation_y = c.use_rotation_z = False
        c.inverse_matrix.identity()
        c.influence = 0
        r.keyframe_insert('constraints["%s"].influence' % c.name, frame=f(25.9))
        c.influence = 1
        r.keyframe_insert('constraints["%s"].influence' % c.name, frame=f(26.0))
        # local offset inside the boat
        for fc in _fcurves(r.animation_data):
            if fc.data_path == 'constraints["%s"].influence' % c.name:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
    # positions inside boat after 26s (relative to boat via constraint)
    key(troot, "location", f(26.0), (0, 1.1, 0.25), "CONSTANT")
    key(froot, "location", f(26.0), (0, -1.0, 0.3), "CONSTANT")
    key(froot, "rotation_euler", f(26.0), (0, 0, math.pi), "CONSTANT")
    key(troot, "rotation_euler", f(26.0), (0, 0, 0), "CONSTANT")


def build_cameras():
    ferry_head = bpy.data.objects["f_head"]
    trav_head = bpy.data.objects["t_head"]
    coin = bpy.data.objects["t_coin"]
    boat = bpy.data.objects["Boat"]
    cams = {}
    c, t = camera("CamWide", 32, (-3.2, -9.5, 2.4), (0.6, 0.5, 0.6), bpy.data.objects["Ferryman"], 5.6)
    key(c, "location", f(0), (-3.2, -9.5, 2.4))
    key(c, "location", f(3.5), (-2.6, -8.3, 2.2))
    cams["wide"] = c
    c, t = camera("CamTrav", 85, (-1.1, 0.6, 1.95), (0.2, -1.2, 1.9), trav_head, 1.8)
    key(c, "location", f(3.5), (-1.1, 0.6, 1.95))
    key(c, "location", f(6.5), (-1.0, 0.35, 1.93))
    cams["trav_mcu"] = c
    c, t = camera("CamFerry", 85, (0.4, -1.0, 1.35), (-0.7, 1.6, 1.3), ferry_head, 1.6)
    key(c, "location", f(6.5), (0.4, -1.0, 1.35))
    key(c, "location", f(13.0), (0.3, -0.6, 1.32))
    cams["ferry_cu"] = c
    c, t = camera("CamCoin", 60, (0.9, -0.2, 0.45), (0.38, 0.5, 0.08), coin, 1.4)
    cams["coin"] = c
    c, t = camera("CamFerry2", 100, (0.3, -0.7, 1.4), (-0.7, 1.6, 1.32), ferry_head, 1.4)
    key(c, "location", f(15.5), (0.3, -0.7, 1.4))
    key(c, "location", f(20.0), (0.15, -0.35, 1.38))
    cams["ferry_cu2"] = c
    c, t = camera("CamTravECU", 135, (-0.5, 0.9, 1.92), (0.2, -1.2, 1.92), trav_head, 1.2)
    key(c, "location", f(20.0), (-0.5, 0.9, 1.92))
    key(c, "location", f(23.0), (-0.42, 0.55, 1.92))
    cams["trav_ecu"] = c
    c, t = camera("CamFerryMS", 50, (0.9, -1.8, 1.3), (-0.7, 1.6, 1.1), ferry_head, 2.8)
    key(c, "location", f(23.0), (0.9, -1.8, 1.3))
    key(c, "location", f(26.0), (0.6, -1.2, 1.4))
    cams["ferry_ms"] = c
    c, t = camera("CamBoat", 35, (-2.0, -8.0, 1.6), (3.0, 2.0, 0.4), boat, 8.0)
    t.parent = None
    key(t, "location", f(26.0), (3.0, 0.0, 0.4))
    key(t, "location", f(31.0), (3.6, 12.0, 0.6))
    cams["boat_wide"] = c
    sc = bpy.context.scene
    for name, s, e in SHOTS:
        m = sc.timeline_markers.new(name, frame=f(s))
        m.camera = cams[name]
    sc.camera = cams["wide"]


def setup_render(test):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = f(END_S) - 1
    sc.render.resolution_x = 720
    sc.render.resolution_y = 1280
    sc.render.resolution_percentage = 50 if test else 100
    ee = sc.eevee
    for attr, v in (("taa_render_samples", 16), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, v)
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.exposure = -0.6
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    # key sun (low, warm, from behind-right for strong rims)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(78), 0, math.radians(160)))
    s = bpy.context.active_object
    s.data.energy = 4.5
    s.data.color = (1.0, 0.70, 0.45)
    s.data.angle = math.radians(2)
    # cool fill from front
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(60), 0, math.radians(-20)))
    s2 = bpy.context.active_object
    s2.data.energy = 0.5
    s2.data.color = (0.45, 0.75, 0.85)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="one still per shot, half res")
    ap.add_argument("--frames", help="A-B frame range to render")
    ap.add_argument("--out", default=os.path.join(HERE, "render"))
    ap.add_argument("--save", help="save .blend here")
    a = ap.parse_args(argv)

    reset()
    build_world()
    boat = build_environment()
    ferry = build_ferryman()
    trav = build_traveller()
    animate(ferry, trav, boat)
    build_cameras()
    setup_render(a.test)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save)
    sc = bpy.context.scene
    os.makedirs(a.out, exist_ok=True)
    if a.test:
        for name, s, e in SHOTS:
            fr = f((s + e) / 2)
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(a.out, f"test_{name}.png")
            bpy.ops.render.render(write_still=True)
        return
    A, B = (sc.frame_start, sc.frame_end)
    if a.frames:
        A, B = map(int, a.frames.split("-"))
    for fr in range(A, B + 1):
        p = os.path.join(a.out, f"f_{fr:04d}.png")
        if os.path.exists(p):
            continue
        sc.frame_set(fr)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
