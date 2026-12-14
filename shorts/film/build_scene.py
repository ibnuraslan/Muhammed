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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import sculpt_head, nose, eye_with_lid, hair_strand, skin_body, robe  # noqa: E402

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
    """Painted-look material.

    Light amount (from real scene lights) is turned into a soft 2-tone painted
    ramp whose shadow edge is broken up by brush-like noise; colours are tinted
    by the light colour (warm key / cool fill), crevices darkened by AO, and a
    warm rim is added where the key light grazes the form.
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    hi = hi or tuple(min(1, c * 1.22 + 0.04) for c in base)

    diff = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    l.new(diff.outputs[0], s2r.inputs[0])
    lum = n.new("ShaderNodeRGBToBW")
    l.new(s2r.outputs["Color"], lum.inputs[0])

    # brush breakup of the terminator
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 38.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 2.5
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    brush = n.new("ShaderNodeMath")
    brush.operation = "MULTIPLY_ADD"
    brush.inputs[1].default_value = 0.18 + paint * 0.6
    l.new(noise.outputs["Fac"], brush.inputs[0])
    l.new(lum.outputs[0], brush.inputs[2])
    shift = n.new("ShaderNodeMath")
    shift.operation = "SUBTRACT"
    shift.inputs[1].default_value = 0.09 + paint * 0.3
    l.new(brush.outputs[0], shift.inputs[0])

    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.10
    cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = 0.26
    cr.elements[1].color = (*base, 1)
    e = cr.elements.new(0.75)
    e.color = (*base, 1)
    e2 = cr.elements.new(0.95)
    e2.color = (*hi, 1)
    l.new(shift.outputs[0], ramp.inputs[0])

    # tint by the colour of the light that hits it (normalised)
    norm = n.new("ShaderNodeMix")
    norm.data_type = "RGBA"
    norm.blend_type = "DIVIDE"
    norm.inputs["Factor"].default_value = 1.0
    l.new(s2r.outputs["Color"], norm.inputs["A"])
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    mx.inputs[1].default_value = 0.05
    l.new(lum.outputs[0], mx.inputs[0])
    l.new(mx.outputs[0], norm.inputs["B"])
    clampc = n.new("ShaderNodeMix")
    clampc.data_type = "RGBA"
    clampc.blend_type = "MIX"
    clampc.clamp_result = True
    clampc.inputs["Factor"].default_value = 0.0
    l.new(norm.outputs["Result"], clampc.inputs["A"])
    tint = n.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 0.45
    l.new(ramp.outputs["Color"], tint.inputs["A"])
    l.new(clampc.outputs["Result"], tint.inputs["B"])

    # ambient occlusion in creases
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.25
    aom = n.new("ShaderNodeMix")
    aom.data_type = "RGBA"
    aom.blend_type = "MULTIPLY"
    l.new(ao.outputs["AO"], aom.inputs["Factor"])
    aom.inputs["Factor"].default_value = 1.0
    inv = n.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    l.new(ao.outputs["AO"], inv.inputs[1])
    aof = n.new("ShaderNodeMath")
    aof.operation = "MULTIPLY"
    aof.inputs[1].default_value = 0.6
    l.new(inv.outputs[0], aof.inputs[0])
    l.new(aof.outputs[0], aom.inputs["Factor"])
    l.new(tint.outputs["Result"], aom.inputs["A"])
    aom.inputs["B"].default_value = (*shadow, 1)

    # paint texture over the surface (low-frequency colour variation)
    pn = n.new("ShaderNodeTexNoise")
    pn.inputs["Scale"].default_value = 6.0
    pn.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], pn.inputs["Vector"])
    mixp = n.new("ShaderNodeMix")
    mixp.data_type = "RGBA"
    mixp.blend_type = "SOFT_LIGHT"
    mixp.inputs["Factor"].default_value = paint * 1.6
    l.new(aom.outputs["Result"], mixp.inputs["A"])
    l.new(pn.outputs["Color"], mixp.inputs["B"])

    # rim where lit and grazing
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.55
    rr.inputs["From Max"].default_value = 0.75
    l.new(lw.outputs["Facing"], rr.inputs["Value"])
    rl = n.new("ShaderNodeMath")
    rl.operation = "MULTIPLY"
    l.new(rr.outputs["Result"], rl.inputs[0])
    l.new(lum.outputs[0], rl.inputs[1])
    rim_mix = n.new("ShaderNodeMix")
    rim_mix.data_type = "RGBA"
    rim_mix.blend_type = "SCREEN"
    rim_amt_node = n.new("ShaderNodeMath")
    rim_amt_node.operation = "MULTIPLY"
    rim_amt_node.inputs[1].default_value = rim_amt * 1.6
    l.new(rl.outputs[0], rim_amt_node.inputs[0])
    l.new(rim_amt_node.outputs[0], rim_mix.inputs["Factor"])
    l.new(mixp.outputs["Result"], rim_mix.inputs["A"])
    rim_mix.inputs["B"].default_value = (*rim, 1)

    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emit or 1.0
    l.new(rim_mix.outputs["Result"], em.inputs["Color"])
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
SKIN_F = (0.74, 0.44, 0.28)       # ferryman, weathered
SKIN_T = (0.70, 0.40, 0.27)       # traveller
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
    cr.elements[1].color = (0.015, 0.045, 0.065, 1)   # deep teal dusk
    e = cr.elements.new(0.12)
    e.color = (0.40, 0.14, 0.10, 1)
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
    water = toon("Water", (0.035, 0.12, 0.14), (0.01, 0.03, 0.045), hi=(0.85, 0.45, 0.22), rim=(1, 0.5, 0.2), rim_amt=0.0, paint=0.25)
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
    L.data.energy = 420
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
_wood_cache = {}


def wood_like(dark=False):
    k = "d" if dark else "l"
    if k not in _wood_cache:
        _wood_cache[k] = toon("Prop" + k, (0.18, 0.11, 0.07) if dark else (0.30, 0.18, 0.10), (0.04, 0.02, 0.02))
    return _wood_cache[k]


def white_mat(name):
    return toon(name, (0.90, 0.86, 0.80), (0.50, 0.42, 0.40), rim_amt=0.0, paint=0.0)


def build_ferryman():
    """Old ferryman: weathered face, white beard and brows, broad flat straw hat."""
    root = empty("Ferryman", loc=(-0.7, 1.6, 0.06))
    robe_m = toon("FRobe", (0.40, 0.23, 0.12), (0.10, 0.05, 0.05), paint=0.18)
    under = toon("FUnder", (0.55, 0.48, 0.36), (0.14, 0.11, 0.10), paint=0.15)
    sash = toon("FSash", (0.10, 0.24, 0.26), TEAL_SH)
    skin = toon("FSkin", SKIN_F, SHADOW_SKIN, paint=0.08)
    hairm = toon("FHair", (0.80, 0.78, 0.74), (0.28, 0.27, 0.30), paint=0.08)
    straw = toon("Straw", (0.66, 0.47, 0.24), (0.15, 0.09, 0.05), paint=0.35)
    # seated body skeleton: hips, spine, neck, shoulders, arms, legs over the edge
    V = [(0, 0, 0.30), (0, 0.02, 0.62), (0, 0.0, 0.90),            # 0 hips 1 chest 2 neck base
         (-0.24, 0, 0.84), (0.24, 0, 0.84),                         # 3,4 shoulders
         (-0.34, -0.12, 0.58), (0.34, -0.12, 0.58),                 # 5,6 elbows
         (-0.30, -0.36, 0.42), (0.36, -0.38, 0.52),                 # 7,8 wrists
         (-0.15, -0.38, 0.26), (0.15, -0.38, 0.26),                 # 9,10 knees
         (-0.15, -0.46, -0.12), (0.15, -0.46, -0.12)]               # 11,12 ankles
    E = [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 6), (5, 7), (6, 8), (0, 9), (0, 10), (9, 11), (10, 12)]
    R = [(0.28, 0.24), (0.26, 0.22), (0.1, 0.1), (0.11, 0.11), (0.11, 0.11), (0.09, 0.09), (0.09, 0.09),
         (0.06, 0.06), (0.06, 0.06), (0.09, 0.09), (0.09, 0.09), (0.07, 0.07), (0.07, 0.07)]
    skin_body("f_body", robe_m, root, V, E, R)
    robe("f_robe", robe_m, root, (0, -0.05, 0.55), 0.27, 0.42, 0.45, folds=11, fold_depth=0.02)
    robe("f_collar", under, root, (0, -0.01, 0.92), 0.11, 0.2, 0.16, folds=5, fold_depth=0.01)
    obj_add("torus", "f_sash", loc=(0, 0, 0.47), scale=(0.29, 0.25, 0.55), mat=sash, parent=root,
            major_radius=1.0, minor_radius=0.13)
    for s, (x, y, z) in ((-1, V[7]), (1, V[8])):
        obj_add("sphere", f"f_hand{s}", loc=(x, y - 0.03, z - 0.03), scale=(0.055, 0.07, 0.065), mat=skin, parent=root)
    for s, (x, y, z) in ((-1, V[11]), (1, V[12])):
        obj_add("sphere", f"f_foot{s}", loc=(x, y - 0.06, z - 0.05), scale=(0.07, 0.12, 0.05), mat=wood_like(), parent=root)
    obj_add("cyl", "f_pole", loc=(0.37, -0.4, 1.1), rot=(-8, 6, 0), scale=(0.025, 0.025, 1.9), mat=wood_like(dark=True), parent=root)
    # head
    head = empty("f_head", loc=(0, 0, 0.98), parent=root)
    obj_add("cyl", "f_neck", loc=(0, 0.01, 0.02), scale=(0.075, 0.075, 0.09), mat=skin, parent=head)
    sculpt_head("f_skull", skin, head, (0, 0, 0.25), size=(0.165, 0.18, 0.215), jaw=0.18, chin=0.05,
                brow=0.09, cheek=0.12, socket=0.09)
    nose("f_nose", skin, head, (0, -0.172, 0.3), length=0.085, width=0.03, bulb=1.25, hook=0.012)
    eyes, lids = [], []
    for s in (-1, 1):
        obj_add("sphere", f"f_ear{s}", loc=(0.165 * s, 0.01, 0.25), scale=(0.025, 0.045, 0.06), mat=skin, parent=head)
        p, lid = eye_with_lid(f"f_eye{s}", head, (0.058 * s, -0.142, 0.285), 0.024, (0.22, 0.16, 0.10), skin, white_mat(f"FW{s}"), flat)
        eyes.append(p)
        lids.append(lid)
        # heavy white brows: a few tapered strands
        for k in range(4):
            hair_strand(f"f_brow{s}{k}", head, [(0.03 * s, -0.175, 0.33 + k * 0.004), (0.065 * s, -0.172, 0.345),
                                                 (0.10 * s, -0.155, 0.335 - k * 0.006)], 0.008, hairm)
        # drooping moustache
        hair_strand(f"f_mous{s}", head, [(0.005 * s, -0.19, 0.205), (0.045 * s, -0.19, 0.19), (0.07 * s, -0.17, 0.14),
                                          (0.08 * s, -0.15, 0.08)], 0.014, hairm)
    # beard: bundle of strands from the jaw line
    for k in range(11):
        a = (k - 5) / 5
        x0 = a * 0.11
        hair_strand(f"f_beard{k}", head, [(x0, -0.13 + abs(a) * 0.06, 0.17), (x0 * 0.9, -0.17, 0.09),
                                           (x0 * 0.6, -0.16, 0.0), (x0 * 0.3, -0.12, -0.07 - (1 - abs(a)) * 0.05)], 0.026, hairm)
    # wispy hair at the back of the head under the hat
    for k in range(9):
        a = (k - 4) / 4
        hair_strand(f"f_hair{k}", head, [(a * 0.12, 0.08, 0.36), (a * 0.13, 0.15, 0.26), (a * 0.12, 0.15, 0.15)], 0.02, hairm)
    mouth = obj_add("sphere", "f_mouth", loc=(0, -0.17, 0.168), scale=(0.03, 0.008, 0.004),
                    mat=flat("FMouth", (0.10, 0.03, 0.03)), parent=head)
    # broad flat straw hat with a rounded crown
    hat = empty("f_hat", loc=(0, 0.0, 0.41), parent=head)
    brim = obj_add("cyl", "f_brim", loc=(0, 0, 0), scale=(0.5, 0.5, 0.012), mat=straw, parent=hat)
    bv = brim.modifiers.new("bev", "BEVEL")
    bv.width = 0.006
    obj_add("sphere", "f_crown", loc=(0, 0, 0.01), scale=(0.19, 0.19, 0.12), mat=straw, parent=hat)
    obj_add("torus", "f_band", loc=(0, 0, 0.035), scale=(0.195, 0.195, 0.35), mat=sash, parent=hat, major_radius=1.0, minor_radius=0.08)
    hat.rotation_euler = (math.radians(-9), 0, 0)
    return root, head, mouth, lids


def build_traveller():
    """Young traveller in a deep red hooded cloak, scar on the cheek, wrapped bundle on her back."""
    root = empty("Traveller", loc=(0.2, -3.6, 0.06))
    root.rotation_euler = (0, 0, math.pi)
    cloak = toon("TCloak", (0.46, 0.07, 0.07), (0.09, 0.02, 0.04), hi=(0.75, 0.16, 0.11), paint=0.18)
    inner = toon("TInner", (0.12, 0.10, 0.12), (0.03, 0.02, 0.04), paint=0.1)
    skin = toon("TSkin", SKIN_T, SHADOW_SKIN, paint=0.05)
    hairm = toon("THair", (0.035, 0.03, 0.035), (0.008, 0.006, 0.01), hi=(0.12, 0.08, 0.08), rim=(0.9, 0.45, 0.25), rim_amt=0.25, paint=0.05)
    wrap = toon("TWrap", (0.78, 0.70, 0.56), (0.24, 0.19, 0.17), paint=0.3)
    # standing body skeleton
    V = [(0, 0, 0.95), (0, 0.0, 1.25), (0, 0, 1.52),
         (-0.19, 0, 1.46), (0.19, 0, 1.46),
         (-0.24, -0.04, 1.18), (0.26, -0.12, 1.2),
         (-0.22, -0.06, 0.95), (0.2, -0.3, 1.08),
         (-0.1, 0, 0.5), (0.1, 0, 0.5), (-0.1, 0.02, 0.08), (0.1, 0.02, 0.08)]
    E = [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 6), (5, 7), (6, 8), (0, 9), (0, 10), (9, 11), (10, 12)]
    R = [(0.17, 0.13), (0.18, 0.13), (0.07, 0.07), (0.08, 0.08), (0.08, 0.08), (0.06, 0.06), (0.06, 0.06),
         (0.045, 0.045), (0.045, 0.045), (0.08, 0.08), (0.08, 0.08), (0.06, 0.06), (0.06, 0.06)]
    skin_body("t_body", inner, root, V, E, R)
    robe("t_cloak", cloak, root, (0, 0.03, 1.5), 0.2, 0.5, 1.42, folds=13, fold_depth=0.035, flare=0.05)
    hand = obj_add("sphere", "t_hand", loc=(0.24, -0.22, 0.98), scale=(0.045, 0.055, 0.06), mat=skin, parent=root)
    bundle = obj_add("cyl", "t_bundle", loc=(0.05, 0.28, 1.25), rot=(0, 28, 0), scale=(0.05, 0.05, 0.8), mat=wrap, parent=root)
    for i in range(5):
        obj_add("torus", f"t_tie{i}", loc=(0, 0, -0.7 + i * 0.35), scale=(1.1, 1.1, 1), mat=cloak, parent=bundle,
                major_radius=1.0, minor_radius=0.15)
    coin = obj_add("cyl", "t_coin", loc=(0, 0, 0), rot=(90, 0, 0), scale=(0.05, 0.05, 0.008),
                   mat=toon("Gold", (1.0, 0.72, 0.20), (0.35, 0.18, 0.04), hi=(1, 0.95, 0.6), rim=(1, 0.9, 0.5), rim_amt=0.6, paint=0.0))
    head = empty("t_head", loc=(0, 0, 1.58), parent=root)
    obj_add("cyl", "t_neck", loc=(0, 0.01, 0.03), scale=(0.055, 0.055, 0.09), mat=skin, parent=head)
    sculpt_head("t_face", skin, head, (0, 0, 0.24), size=(0.135, 0.15, 0.185), jaw=0.32, chin=0.04,
                brow=0.04, cheek=0.06, socket=0.06)
    nose("t_nose", skin, head, (0, -0.142, 0.27), length=0.06, width=0.02, bulb=0.95)
    lids = []
    for s in (-1, 1):
        p, lid = eye_with_lid(f"t_eye{s}", head, (0.05 * s, -0.118, 0.262), 0.021, (0.85, 0.50, 0.10), skin, white_mat(f"TW{s}"), flat)
        lid.rotation_euler = (math.radians(-38), 0, 0)   # narrowed, intense look
        lids.append(lid)
        hair_strand(f"t_brow{s}", head, [(0.025 * s, -0.142, 0.3), (0.055 * s, -0.145, 0.312), (0.085 * s, -0.128, 0.305)], 0.006, hairm)
    obj_add("cube", "t_scar", loc=(-0.062, -0.121, 0.205), rot=(0, 50, 18), scale=(0.032, 0.0025, 0.0018),
            mat=flat("Scar", (0.45, 0.10, 0.10)), parent=head)
    mouth = obj_add("sphere", "t_mouth", loc=(0, -0.134, 0.152), scale=(0.022, 0.007, 0.0035),
                    mat=flat("TMouth", (0.38, 0.12, 0.12)), parent=head)
    # dark hair: fringe strands sweeping across the forehead + locks framing the face
    for k in range(16):
        a = (k - 7.5) / 7.5
        hair_strand(f"t_fringe{k}", head, [(a * 0.1, -0.04, 0.42), (a * 0.11 - 0.02, -0.135, 0.37),
                                            (a * 0.12 - 0.035, -0.15, 0.32 + abs(a) * 0.04 + (k % 3) * 0.008)], 0.011, hairm)
    for s in (-1, 1):
        for k in range(3):
            hair_strand(f"t_lock{s}{k}", head, [(0.11 * s, -0.08 + k * 0.03, 0.36), (0.13 * s, -0.09 + k * 0.03, 0.22),
                                                 (0.12 * s, -0.06 + k * 0.03, 0.05)], 0.02, hairm)
    obj_add("sphere", "t_hairtop", loc=(0, 0.02, 0.33), scale=(0.15, 0.16, 0.12), mat=hairm, parent=head)
    # hood: open shell around the head
    import bmesh as _bm
    me = bpy.data.meshes.new("t_hoodm")
    bm = _bm.new()
    _bm.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    # remove the face opening (front, between chin and forehead)
    kill = [v for v in bm.verts if v.co.y < -0.35 and -0.75 < v.co.z < 0.62 and abs(v.co.x) < 0.8]
    _bm.ops.delete(bm, geom=kill, context="VERTS")
    for v in bm.verts:
        v.co.x *= 0.21
        v.co.y = v.co.y * 0.24 + 0.02
        v.co.z = v.co.z * 0.27
    bm.to_mesh(me)
    bm.free()
    hood = bpy.data.objects.new("t_hood", me)
    bpy.context.collection.objects.link(hood)
    hood.parent = head
    hood.location = (0, 0.01, 0.27)
    me.materials.append(cloak)
    for p in me.polygons:
        p.use_smooth = True
    hood.modifiers.new("sol", "SOLIDIFY").thickness = 0.025
    sd = hood.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = 1
    return root, head, mouth, hand, coin, lids


# ---------------------------------------------------------------- animation
def blink(lids, frames, rest_deg):
    for lid in lids:
        for fr in frames:
            key(lid, "rotation_euler", fr - 1, (math.radians(rest_deg), 0, 0))
            key(lid, "rotation_euler", fr, (math.radians(-95), 0, 0))
            key(lid, "rotation_euler", fr + 1, (math.radians(rest_deg), 0, 0))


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
    froot, fhead, fmouth, flids = ferry
    troot, thead, tmouth, thand, coin, tlids = trav
    sc = bpy.context.scene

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
    # hold facing directions until the boat shot
    key(troot, "rotation_euler", f(25.9), (0, 0, math.pi), "CONSTANT")
    key(froot, "rotation_euler", f(25.9), (0, 0, math.radians(35)), "CONSTANT")
    # put both characters in the boat for the last shot
    key(troot, "location", f(25.9), (0.2, -1.2, 0.06), "CONSTANT")
    key(troot, "location", f(26.0), (0, 0, 0), "CONSTANT")
    key(froot, "location", f(25.9), (-0.7, 1.6, 0.36), "CONSTANT")
    key(froot, "location", f(26.0), (0, 0, 0), "CONSTANT")

    # blinks and lip sync
    blink(flids, [f(t) for t in (2.0, 9.2, 13.6, 18.7, 25.0)], -28)
    blink(tlids, [f(t) for t in (5.8, 11.0, 15.2, 21.9)], -38)
    for line, who, t in LINES:
        lipsync(fmouth if who == "ferry" else tmouth, line, t, 2.6)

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
    c, t = camera("CamTravECU", 105, (-0.5, 0.9, 1.92), (0.2, -1.2, 1.92), trav_head, 1.2)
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
    for attr, v in (("taa_render_samples", 8), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, v)
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.exposure = -1.15
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.6
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    ls = vl.freestyle_settings.linesets[0] if vl.freestyle_settings.linesets else vl.freestyle_settings.linesets.new("Ink")
    ls.select_by_collection = True
    ls.collection = bpy.data.collections.get("Ink")
    ls.select_silhouette = ls.select_border = True
    ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("InkStyle")
    ls.linestyle.color = (0.10, 0.04, 0.03)
    ls.linestyle.thickness = 1.1
    ls.linestyle.alpha = 0.85
    # key sun (low, warm, from behind-right for strong rims)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(78), 0, math.radians(160)))
    s = bpy.context.active_object
    s.data.energy = 3.6
    s.data.color = (1.0, 0.70, 0.45)
    s.data.angle = math.radians(2)
    # cool fill from front
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(60), 0, math.radians(-20)))
    s2 = bpy.context.active_object
    s2.data.energy = 0.35
    s2.data.color = (0.45, 0.75, 0.85)

    # ---- painterly post: Kuwahara (paint strokes) + soft bloom glow
    try:
        if hasattr(sc, "compositing_node_group"):
            tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
            sc.compositing_node_group = tree
            gi = tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput")
            out_in = out.inputs[0]
        else:
            sc.use_nodes = True
            tree = sc.node_tree
            tree.nodes.clear()
            out = tree.nodes.new("CompositorNodeComposite")
            out_in = out.inputs[0]
        rl = tree.nodes.new("CompositorNodeRLayers")
        kuw = tree.nodes.new("CompositorNodeKuwahara")
        for nm, v in (("variation", "ANISOTROPIC"),):
            if hasattr(kuw, nm):
                setattr(kuw, nm, v)
        for sock_name, v in (("Size", 4 if not test else 2), ("Uniformity", 4), ("Sharpness", 0.6), ("Eccentricity", 1.0)):
            if sock_name in kuw.inputs:
                kuw.inputs[sock_name].default_value = v
        if hasattr(kuw, "size"):
            kuw.size = 4 if not test else 2
        glare = tree.nodes.new("CompositorNodeGlare")
        for nm, v in (("glare_type", "BLOOM"), ("quality", "MEDIUM"), ("threshold", 0.75), ("size", 8), ("mix", -0.75)):
            if hasattr(glare, nm):
                try:
                    setattr(glare, nm, v)
                except Exception:
                    pass
        for sock_name, v in (("Threshold", 0.75), ("Strength", 0.35), ("Size", 0.6)):
            if sock_name in glare.inputs:
                try:
                    glare.inputs[sock_name].default_value = v
                except Exception:
                    pass
        if "Type" in glare.inputs:
            try:
                glare.inputs["Type"].default_value = "Bloom"
            except Exception as ex2:
                print("glare type", ex2)
        tree.links.new(rl.outputs["Image"], kuw.inputs[0])
        tree.links.new(kuw.outputs[0], glare.inputs[0])
        tree.links.new(glare.outputs[0], out_in)
        print("COMPOSITOR OK", [i.name for i in kuw.inputs], [i.name for i in glare.inputs])
    except Exception as ex:
        print("COMPOSITOR FAILED", ex)



def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="one still per shot, half res")
    ap.add_argument("--frames", help="A-B frame range to render")
    ap.add_argument("--out", default=os.path.join(HERE, "render"))
    ap.add_argument("--save", help="save .blend here")
    ap.add_argument("--lowq", action="store_true", help="fast preview: half res, few samples")
    ap.add_argument("--shots", help="comma list of shot names for --test")
    a = ap.parse_args(argv)

    reset()
    build_world()
    boat = build_environment()
    ferry = build_ferryman()
    trav = build_traveller()
    ink = bpy.data.collections.new("Ink")
    bpy.context.scene.collection.children.link(ink)
    skip = ("River", "glint", "Sun", "hill", "pine", "mist")
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE") and not o.name.startswith(skip) and not o.hide_render:
            ink.objects.link(o)
    animate(ferry, trav, boat)
    build_cameras()
    setup_render(a.test)
    if a.lowq:
        sc0 = bpy.context.scene
        sc0.render.resolution_percentage = 50
        sc0.eevee.taa_render_samples = 2
        sc0.render.line_thickness = 1.0
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save)
    sc = bpy.context.scene
    os.makedirs(a.out, exist_ok=True)
    if a.test:
        for name, s, e in SHOTS:
            if a.shots and name not in a.shots.split(","):
                continue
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
