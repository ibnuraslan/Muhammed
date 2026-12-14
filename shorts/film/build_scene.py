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
from chars import (sculpt_head, nose, eye_with_lid, hair_strand, skin_body, robe, lower_lid,  # noqa: E402
                   ellipsoid, mouth_rig, ink_line, hand, arm, hair_cap, lock, leg, hair_shell, ribbon, beard_mass)

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 12

# ---------------------------------------------------------------- timeline
# (shot, start_s, end_s)
SHOTS = [  # (name, start_s, end_s) - see STORYBOARD.md
    ("s01_est", 0.0, 1.6), ("s02_rope", 1.6, 2.8), ("s03_boots", 2.8, 4.0), ("s04_trav", 4.0, 6.2),
    ("s05_ferry_up", 6.2, 7.2), ("s06_ots", 7.2, 9.4), ("s07_sun", 9.4, 10.6), ("s08_ferry", 10.6, 13.0),
    ("s09_eyes", 13.0, 13.7), ("s10_hand", 13.7, 14.4), ("s11_flick", 14.4, 15.4), ("s12_land", 15.4, 16.2),
    ("s13_trav", 16.2, 17.9), ("s14_pov", 17.9, 18.7), ("s15_ferry", 18.7, 20.4), ("s16_profile", 20.4, 22.6),
    ("s17_ecu", 22.6, 24.7), ("s18_react", 24.7, 25.6), ("s19_pickup", 25.6, 26.4), ("s20_toss", 26.4, 27.2),
    ("s21_stand", 27.2, 29.6), ("s22_step", 29.6, 30.6), ("s23_push", 30.6, 31.5), ("s24_away", 31.5, 35.0),
]
# dialogue: (file, speaker, start_s)
LINES = [
    ("l1", "trav", 4.2),
    ("l2", "ferry", 7.3),
    ("l3", "trav", 16.4),
    ("l4", "ferry", 18.9),
    ("l5", "trav", 22.75),
    ("l6", "ferry", 27.5),
]
END_S = SHOTS[-1][2]


def f(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def toon(name, base, shadow, hi=None, rim=(1.0, 0.62, 0.35), rim_amt=0.35, paint=0.08, emit=0.0, brush=None):
    """Painted-look material.

    Light amount (from real scene lights) is turned into a soft 2-tone painted
    ramp whose shadow edge is broken up by brush-like noise; colours are tinted
    by the light colour (warm key / cool fill), crevices darkened by AO, and a
    warm rim is added where the key light grazes the form.
    """
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*base, 1)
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
    brush_amt = brush
    brush = n.new("ShaderNodeMath")
    brush.operation = "MULTIPLY_ADD"
    brush.inputs[1].default_value = (0.18 + paint * 0.6) if brush_amt is None else brush_amt
    l.new(noise.outputs["Fac"], brush.inputs[0])
    l.new(lum.outputs[0], brush.inputs[2])
    shift = n.new("ShaderNodeMath")
    shift.operation = "SUBTRACT"
    shift.inputs[1].default_value = (0.09 + paint * 0.3) if brush_amt is None else brush_amt / 2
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
    m.diffuse_color = (*color, 1)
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
        "cyl": lambda: bpy.ops.mesh.primitive_cylinder_add(**({"vertices": 32} | kw)),
        "cone": lambda: bpy.ops.mesh.primitive_cone_add(**({"vertices": 32} | kw)),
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
    """Painted dusk sky: deep teal zenith -> rose -> amber horizon, with drifting clouds."""
    w = bpy.data.worlds.new("Dusk")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputWorld")
    bg = n.new("ShaderNodeBackground")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    mp = n.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = 0.0
    mp.inputs["From Max"].default_value = 0.6
    l.new(sep.outputs["Z"], mp.inputs["Value"])
    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (1.0, 0.45, 0.13, 1)      # amber horizon
    cr.elements[1].position = 0.55
    cr.elements[1].color = (0.008, 0.03, 0.05, 1)    # deep teal zenith
    for pos, col in ((0.06, (0.85, 0.25, 0.12)), (0.16, (0.36, 0.10, 0.13)), (0.3, (0.05, 0.09, 0.13))):
        e = cr.elements.new(pos)
        e.color = (*col, 1)
    l.new(mp.outputs["Result"], ramp.inputs[0])
    # clouds: stretched noise bands, lit warm from below near the horizon
    mapping = n.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.2, 1.2, 7.0)
    l.new(tc.outputs["Generated"], mapping.inputs["Vector"])
    cn = n.new("ShaderNodeTexNoise")
    cn.inputs["Scale"].default_value = 3.0
    cn.inputs["Detail"].default_value = 6.0
    cn.inputs["Roughness"].default_value = 0.6
    l.new(mapping.outputs["Vector"], cn.inputs["Vector"])
    cramp = n.new("ShaderNodeValToRGB")
    cramp.color_ramp.elements[0].position = 0.5
    cramp.color_ramp.elements[1].position = 0.68
    l.new(cn.outputs["Fac"], cramp.inputs[0])
    band = n.new("ShaderNodeMapRange")          # clouds only in a band above the horizon
    band.inputs["From Min"].default_value = 0.52
    band.inputs["From Max"].default_value = 0.6
    band.inputs["To Min"].default_value = 0.0
    band.inputs["To Max"].default_value = 1.0
    l.new(sep.outputs["Z"], band.inputs["Value"])
    fade = n.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 0.68
    fade.inputs["From Max"].default_value = 0.85
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    l.new(sep.outputs["Z"], fade.inputs["Value"])
    m1 = n.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    l.new(cramp.outputs["Color"], m1.inputs[0])
    l.new(band.outputs["Result"], m1.inputs[1])
    m2 = n.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    l.new(m1.outputs[0], m2.inputs[0])
    l.new(fade.outputs["Result"], m2.inputs[1])
    ccol = n.new("ShaderNodeValToRGB")          # cloud colour by height: glowing underside -> dusky top
    ccol.color_ramp.elements[0].color = (1.0, 0.5, 0.25, 1)
    ccol.color_ramp.elements[1].color = (0.12, 0.07, 0.12, 1)
    l.new(mp.outputs["Result"], ccol.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(m2.outputs[0], mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(ccol.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], bg.inputs["Color"])
    # full sky for the camera, but only a little sky light on the characters (so key lights shape faces)
    lp = n.new("ShaderNodeLightPath")
    st = n.new("ShaderNodeMapRange")
    st.inputs["To Min"].default_value = 0.22
    st.inputs["To Max"].default_value = 1.0
    l.new(lp.outputs["Is Camera Ray"], st.inputs["Value"])
    l.new(st.outputs["Result"], bg.inputs["Strength"])
    l.new(bg.outputs[0], out.inputs[0])


def build_environment():
    water = toon("Water", (0.03, 0.11, 0.13), (0.008, 0.025, 0.04), hi=(0.9, 0.48, 0.22), rim=(1, 0.5, 0.2), rim_amt=0.0, paint=0.3)
    river = obj_add("plane", "River", loc=(0, 30, -0.6), scale=(80, 80, 1), mat=water)
    # long sunset reflection on the water
    glit = flat("Glitter", (1.0, 0.55, 0.22), 2.4)
    for i in range(40):
        y = 6 + i * 1.6
        w_ = 0.25 + i * 0.09
        obj_add("plane", f"glint{i}", loc=((i * 7 % 5 - 2) * 0.35 + 4 + i * 0.2, y, -0.585), scale=(w_, 0.04 + i * 0.003, 1), mat=glit)
    obj_add("sphere", "Sun", loc=(18, 95, 4.5), scale=(5, 5, 5), mat=flat("SunM", (1.0, 0.66, 0.34), 7.0))
    # far bank: layered hills fading into haze
    layers = [(78, (0.30, 0.15, 0.15), 6), (60, (0.15, 0.09, 0.12), 7), (44, (0.06, 0.06, 0.09), 8)]
    for layer, (y, col, n_) in enumerate(layers):
        hm = flat(f"Hill{layer}", col)
        for i in range(n_):
            x = -45 + i * (90 / (n_ - 1)) + (i * 7 % 5)
            obj_add("sphere", f"hill{layer}_{i}", loc=(x, y, -2), scale=(10 + (i * 3 % 5), 4, 3 + (i * 5 % 4) + layer * 1.2), mat=hm)
        if layer >= 1:
            for i in range(30):
                x = -45 + i * 3.1 + (i * 13 % 3)
                h = 2.2 + (i * 7 % 5) * 0.6
                obj_add("cone", f"pine{layer}_{i}", loc=(x, y - 4, -0.6 + h / 2 + (i % 4) * 0.4),
                        scale=(0.8, 0.8, h / 2), mat=hm, smooth=False)
    # far village on the opposite bank: dark houses, warm windows, a little pagoda roof
    house = flat("House", (0.035, 0.035, 0.05))
    win = flat("Window", (1.0, 0.6, 0.25), 4.0)
    for i in range(9):
        x = -14 + i * 2.6 + (i * 5 % 3) * 0.4
        y = 40 + (i % 3) * 0.8
        hh = 0.9 + (i * 3 % 4) * 0.25
        obj_add("cube", f"house{i}", loc=(x, y, -0.6 + hh / 2), scale=(0.9, 0.6, hh / 2), mat=house)
        obj_add("cone", f"roof{i}", loc=(x, y, -0.6 + hh + 0.25), scale=(1.3, 0.9, 0.3), mat=house, vertices=4, smooth=False)
        if i % 2 == 0 or i == 5:
            obj_add("plane", f"win{i}", loc=(x + 0.2, y - 0.61, -0.6 + hh * 0.55), rot=(90, 0, 0), scale=(0.14, 0.12, 1), mat=win)
    for k in range(3):
        obj_add("cone", f"pagoda{k}", loc=(-2.0, 41.5, 0.6 + k * 0.7), scale=(1.4 - k * 0.3, 1.4 - k * 0.3, 0.25), mat=house, vertices=4, smooth=False)
        obj_add("cube", f"pagodab{k}", loc=(-2.0, 41.5, 0.35 + k * 0.7), scale=(0.7 - k * 0.15, 0.7 - k * 0.15, 0.25), mat=house)
    # village lights reflected on the water
    for i in range(6):
        obj_add("plane", f"vglint{i}", loc=(-13 + i * 4.3, 38.5 - i * 0.2, -0.585), scale=(0.08, 1.4, 1), mat=flat(f"VG{i}", (1, 0.55, 0.22), 1.2))
    # mist layers
    for i, (y, z, a) in enumerate([(14, 0.0, 0.18), (24, 0.3, 0.3), (34, 0.6, 0.38), (48, 1.0, 0.45), (66, 1.6, 0.5)]):
        obj_add("plane", f"mist{i}", loc=(0, y, z), rot=(90, 0, 0), scale=(70, 1.6 + i * 0.3, 1),
                mat=flat(f"MistM{i}", (0.80, 0.42, 0.28), 0.65, alpha=a))
    # near shore: rocks and reeds left of the dock
    rock = toon("Rock", (0.16, 0.14, 0.14), (0.03, 0.03, 0.04), paint=0.35)
    reed = toon("Reed", (0.22, 0.24, 0.10), (0.03, 0.05, 0.03), paint=0.2)
    import random
    rnd = random.Random(4)
    for i in range(14):
        x, y = rnd.uniform(-7, -2.2), rnd.uniform(-7, 4)
        s = rnd.uniform(0.25, 0.7)
        o = obj_add("ico", f"rock{i}", loc=(x, y, -0.62 + s * 0.3), scale=(s, s * 0.8, s * 0.6), mat=rock, smooth=False)
        o.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
    for i in range(70):
        x, y = rnd.uniform(-6.5, -2.0), rnd.uniform(-7, 5)
        h = rnd.uniform(0.6, 1.4)
        hair_strand(f"reed{i}", None, [(x, y, -0.6), (x + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.1, 0.1), -0.6 + h * 0.6),
                                        (x + rnd.uniform(-0.25, 0.25), y + rnd.uniform(-0.2, 0.2), -0.6 + h)], 0.012, reed)
    # birds crossing the sky
    bird = flat("Bird", (0.03, 0.02, 0.03))
    for i in range(5):
        b = empty(f"bird{i}", loc=(-30 + i * 1.6, 70 + i, 14 + (i % 2) * 1.2))
        for s in (-1, 1):
            obj_add("cone", f"bwing{i}{s}", loc=(0.35 * s, 0, 0), rot=(0, 90 * s, 0), scale=(0.08, 0.02, 0.4), mat=bird, parent=b, smooth=False)

    # ---- dock (longer), mooring post, crate, lantern
    wood = toon("Wood", (0.36, 0.21, 0.11), (0.07, 0.045, 0.045), paint=0.25)
    wood_dark = toon("WoodDark", (0.20, 0.12, 0.07), (0.045, 0.03, 0.03), paint=0.25)
    for i in range(18):
        obj_add("cube", f"plank{i}", loc=((i * 3 % 5 - 2) * 0.01, -6 + i * 0.52, 0), rot=(0, (i % 3 - 1) * 0.6, (i * 37 % 5 - 2) * 0.6),
                scale=(1.6, 0.245, 0.06), mat=wood)
    for x in (-1.5, 1.5):
        for y in (-5.5, -2, 1.2, 2.8):
            obj_add("cyl", f"post{x}{y}", loc=(x, y, -0.5), scale=(0.13, 0.13, 1.0), mat=wood_dark)
    obj_add("cyl", "moor_post", loc=(1.3, 0.9, 0.22), scale=(0.08, 0.08, 0.24), mat=wood_dark)
    obj_add("torus", "moor_rope", loc=(1.3, 0.9, 0.32), scale=(0.1, 0.1, 0.25), mat=toon("Rope", (0.55, 0.45, 0.30), (0.15, 0.1, 0.07), paint=0.3),
            major_radius=1.0, minor_radius=0.25)
    obj_add("cube", "crate", loc=(0.7, 1.75, 0.27), rot=(0, 0, 8), scale=(0.3, 0.26, 0.21), mat=wood_dark)
    obj_add("cyl", "lantern_post", loc=(1.45, 2.4, 0.95), scale=(0.08, 0.08, 1.0), mat=wood_dark)
    obj_add("cube", "lantern_arm", loc=(1.2, 2.4, 1.9), scale=(0.28, 0.035, 0.035), mat=wood_dark)
    lant = empty("lantern_piv", loc=(0.95, 2.4, 1.88))
    lant_glow = flat("LanternGlow", (1.0, 0.62, 0.25), 6.0)
    obj_add("cyl", "lantern", loc=(0, 0, -0.28), scale=(0.13, 0.13, 0.19), mat=lant_glow, parent=lant)
    obj_add("cone", "lantern_cap", loc=(0, 0, -0.04), scale=(0.19, 0.19, 0.08), mat=wood_dark, parent=lant)
    bpy.ops.object.light_add(type="POINT", location=(0.95, 2.25, 1.58))
    L = bpy.context.active_object
    L.name = "LanternLight"
    L.data.energy = 450
    L.data.color = (1.0, 0.55, 0.22)
    L.data.shadow_soft_size = 0.15
    # the ferryman's pole leaning on the lantern post (he takes it later)
    obj_add("cyl", "pole_dock", loc=(1.62, 2.2, 1.0), rot=(8, 4, 0), scale=(0.022, 0.022, 1.9), mat=wood_dark)
    boat = build_boat(wood, wood_dark)
    return boat


def build_boat(wood, wood_dark):
    import bmesh
    me = bpy.data.meshes.new("Hull")
    bm = bmesh.new()
    rings = []
    L, segs = 4.2, 18
    for i in range(segs + 1):
        t = i / segs
        y = (t - 0.5) * L
        w = math.sin(math.pi * t) ** 0.6 * 0.72 + 0.02
        d = math.sin(math.pi * t) ** 0.5 * 0.45 + 0.05
        lift = (abs(t - 0.5) * 2) ** 3 * 0.4
        ring = []
        for a in range(11):
            ang = math.pi * a / 10
            ring.append(bm.verts.new((math.cos(ang) * w, y, -math.sin(ang) * d + lift)))
        rings.append(ring)
    for i in range(segs):
        for a in range(10):
            bm.faces.new((rings[i][a], rings[i + 1][a], rings[i + 1][a + 1], rings[i][a + 1]))
    bm.to_mesh(me)
    bm.free()
    boat = bpy.data.objects.new("Boat", me)
    bpy.context.collection.objects.link(boat)
    me.materials.append(wood)
    boat.modifiers.new("thick", "SOLIDIFY").thickness = 0.05
    for p in me.polygons:
        p.use_smooth = True
    boat.location = (2.55, 0.6, -0.45)
    # hull planks painted as ink lines
    ink = flat("HullInk", (0.08, 0.04, 0.03))
    for k in range(3):
        pts = []
        for i in range(0, segs + 1, 3):
            t = i / segs
            y = (t - 0.5) * L
            w = math.sin(math.pi * t) ** 0.6 * 0.72 + 0.03
            pts.append((w * (0.98 - k * 0.12), y, -0.06 - k * 0.12 + (abs(t - 0.5) * 2) ** 3 * 0.4))
        hair_strand(f"hullline{k}", boat, pts, 0.004, ink, taper=False)
    obj_add("cube", "seat", loc=(0, 0.4, 0.05), scale=(0.62, 0.12, 0.03), mat=wood_dark, parent=boat)
    obj_add("cube", "seat2", loc=(0, -0.9, 0.05), scale=(0.58, 0.12, 0.03), mat=wood_dark, parent=boat)
    obj_add("cyl", "bowpost", loc=(0, 2.0, 0.6), scale=(0.04, 0.04, 0.45), mat=wood_dark, parent=boat)
    obj_add("cyl", "bowlantern", loc=(0, 2.0, 1.05), scale=(0.09, 0.09, 0.12), mat=flat("BowGlow", (1, 0.6, 0.25), 6), parent=boat)
    bpy.ops.object.light_add(type="POINT", location=(0, 2.0, 1.0))
    bl = bpy.context.active_object
    bl.parent = boat
    bl.data.energy = 90
    bl.data.color = (1.0, 0.55, 0.22)
    # ripple rings around the hull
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
    """Old ferryman (original design): weathered lined face, white beard and heavy brows,
    broad flat straw hat, coarse brown coat with crossed collar, long pole."""
    root = empty("Ferryman", loc=(0.7, 1.75, 0.18))
    robe_m = toon("FRobe", (0.36, 0.20, 0.10), (0.08, 0.04, 0.04), paint=0.22)
    under = toon("FUnder", (0.52, 0.45, 0.33), (0.13, 0.10, 0.09), paint=0.18)
    sash = toon("FSash", (0.09, 0.22, 0.24), TEAL_SH, paint=0.15)
    skin = toon("FSkin", SKIN_F, SHADOW_SKIN, paint=0.1, brush=0.04)
    lip = toon("FLip", (0.55, 0.28, 0.22), (0.2, 0.08, 0.07), paint=0.05)
    hairm = toon("FHair", (0.80, 0.78, 0.74), (0.30, 0.29, 0.32), paint=0.08)
    straw = toon("Straw", (0.62, 0.44, 0.22), (0.14, 0.08, 0.05), paint=0.4)
    inkm = flat("FInk", (0.16, 0.07, 0.05))
    # seated torso + legs (arms are separate so they can move)
    V = [(0, 0, 0.30), (0, 0.02, 0.62), (0, 0.0, 0.88), (-0.2, 0, 0.84), (0.2, 0, 0.84)]
    E = [(0, 1), (1, 2), (2, 3), (2, 4)]
    R = [(0.27, 0.23), (0.25, 0.21), (0.11, 0.1), (0.12, 0.12), (0.12, 0.12)]
    skin_body("f_body", robe_m, root, V, E, R)
    robe("f_robe", robe_m, root, (0, -0.05, 0.56), 0.26, 0.44, 0.48, folds=12, fold_depth=0.035)
    # crossed collar bands (left over right)
    for s in (-1, 1):
        hair_strand(f"f_collar{s}", root, [(0.1 * s, -0.03, 0.92), (0.05 * s, -0.2, 0.74), (-0.03 * s, -0.25, 0.5 + 0.03 * s)],
                    0.028, under, taper=False)
    obj_add("torus", "f_sash", loc=(0, -0.01, 0.47), scale=(0.28, 0.25, 0.6), mat=sash, parent=root,
            major_radius=1.0, minor_radius=0.13)
    # arms: right hand on the pole, left resting on knee
    fr_sh, fr_el = arm("f_armR", root, (0.24, 0, 0.82), (0.08, -0.1, -0.24), (0.04, -0.24, -0.04), 0.075, 0.085,
                       robe_m, skin, hand_rot=(70, 0, 90), curl=0.9)
    fl_sh, fl_el = arm("f_armL", root, (-0.24, 0, 0.82), (-0.06, -0.08, -0.26), (0.02, -0.22, -0.1), 0.075, 0.085,
                       robe_m, skin, hand_rot=(40, 0, -10), curl=0.5)
    for nm_, (sh_, el_) in (("R", (fr_sh, fr_el)), ("L", (fl_sh, fl_el))):
        robe(f"f_sleeve{nm_}", robe_m, sh_, (0, 0, 0.03), 0.085, 0.12, 0.3, folds=7, fold_depth=0.012)
        robe(f"f_cuff{nm_}", robe_m, el_, (0, 0, 0.02), 0.1, 0.13, 0.17, folds=6, fold_depth=0.01)
    boot = toon("FBoot", (0.16, 0.10, 0.07), (0.04, 0.025, 0.02), paint=0.2)
    trousers = toon("FTrousers", (0.22, 0.20, 0.17), (0.05, 0.045, 0.045), paint=0.2)
    f_legs = [leg(f"f_leg{s}", root, (0.13 * s, 0, 0.3), 0.38, 0.4, 0.085, 0.06, trousers, boot) for s in (-1, 1)]
    # rope coil he works in his lap
    coil = obj_add("torus", "f_coil", loc=(0, -0.3, 0.44), rot=(20, 0, 0), scale=(0.14, 0.14, 0.45),
                   mat=toon("RopeC", (0.55, 0.45, 0.30), (0.15, 0.1, 0.07), paint=0.3), parent=root, major_radius=1.0, minor_radius=0.18)
    pole = obj_add("cyl", "f_pole", loc=(0.36, -0.36, 0.95), rot=(-8, 6, 0), scale=(0.022, 0.022, 1.9), mat=wood_like(dark=True), parent=root)
    pole.hide_render = True
    # ---- head
    head = empty("f_head", loc=(0, 0, 0.96), parent=root)
    obj_add("cone", "f_neck", loc=(0, 0.01, 0.03), scale=(0.08, 0.075, 0.09), mat=skin, parent=head, radius1=1.0, radius2=0.8)
    sculpt_head("f_skull", skin, head, (0, 0, 0.25), size=(0.16, 0.175, 0.21), jaw=0.16, chin=0.05,
                brow=0.11, cheek=0.14, socket=0.1)
    nose("f_nose", skin, head, (0, -0.168, 0.31), length=0.09, width=0.03, bulb=1.3, hook=0.014)
    for s in (-1, 1):
        ellipsoid(f"f_nostril{s}", head, (0.022 * s, -0.188, 0.222), (0.012, 0.01, 0.007), skin)
    lids = []
    for s in (-1, 1):
        ear = ellipsoid(f"f_ear{s}", head, (0.158 * s, 0.015, 0.26), (0.02, 0.042, 0.062), skin, rot=(0, 0, -15 * s))
        p, lid = eye_with_lid(f"f_eye{s}", head, (0.056 * s, -0.138, 0.288), 0.023, (0.24, 0.17, 0.10), skin, white_mat(f"FW{s}"), flat)
        lid.rotation_euler = (math.radians(-22), 0, math.radians(8 * s))   # heavy, tired lids
        lower_lid(f"f_llid{s}", p, 0.023, skin)
        lids.append(lid)
        # heavy brows: clumps sweeping outward and down at the ends
        for k in range(6):
            o = 0.006 * k
            hair_strand(f"f_brow{s}{k}", head, [(0.022 * s, -0.172, 0.326 + o * 0.3), (0.06 * s, -0.172, 0.342 + o * 0.4),
                                                 (0.105 * s, -0.15, 0.322 - o * 0.8)], 0.0075, hairm)
        # painted wrinkles: crow's feet, under-eye bags, nasolabial folds, cheek lines
        for k in range(3):
            ink_line(f"f_crow{s}{k}", head, [(0.09 * s, -0.125, 0.29 + (k - 1) * 0.012), (0.115 * s, -0.11, 0.29 + (k - 1) * 0.02)], inkm, 0.0013)
        ink_line(f"f_bag{s}", head, [(0.035 * s, -0.155, 0.258), (0.058 * s, -0.157, 0.25), (0.08 * s, -0.147, 0.258)], inkm, 0.0014)
        ink_line(f"f_naso{s}", head, [(0.032 * s, -0.172, 0.235), (0.05 * s, -0.165, 0.19), (0.058 * s, -0.152, 0.15)], inkm, 0.0018)
        ink_line(f"f_cheek{s}", head, [(0.095 * s, -0.125, 0.21), (0.1 * s, -0.115, 0.16)], inkm, 0.0012)
        # drooping moustache
        hair_strand(f"f_mous{s}", head, [(0.004 * s, -0.192, 0.205), (0.04 * s, -0.19, 0.192), (0.064 * s, -0.172, 0.15),
                                          (0.072 * s, -0.155, 0.095)], 0.013, hairm)
    for k in range(3):   # forehead lines
        ink_line(f"f_fore{k}", head, [(-0.07, -0.158 + k * 0.004, 0.37 + k * 0.016), (0, -0.165 + k * 0.004, 0.375 + k * 0.016),
                                       (0.07, -0.158 + k * 0.004, 0.37 + k * 0.016)], inkm, 0.0012)
    jaw, mouth = mouth_rig("f_mouth", head, (0, -0.157, 0.172), 0.027, lip, flat("FMouthIn", (0.08, 0.02, 0.02)), full=0.35)
    ink_line("f_mouthline", head, [(-0.026, -0.165, 0.176), (0.0, -0.1685, 0.173), (0.026, -0.165, 0.176)], inkm, 0.0014)
    # beard: sculpted mass + flowing, uneven tapered clumps on top
    beard_mass("f_beardmass", head, (0, -0.105, 0.17), 0.105, 0.075, 0.3, hairm)
    import random as _r
    rr = _r.Random(9)
    for k in range(16):
        a = (k - 7.5) / 7.5
        x0 = a * 0.085
        wob = rr.uniform(-0.012, 0.012)
        ln = 0.2 + (1 - abs(a)) * 0.12 + rr.uniform(-0.02, 0.03)
        ribbon(f"f_beard{k}", head, [(x0, -0.12 + abs(a) * 0.04, 0.16), (x0 * 0.92 + wob, -0.175 + abs(a) * 0.03, 0.08),
                                     (x0 * 0.6 - wob, -0.17, 0.16 - ln * 0.6), (x0 * 0.25 + wob, -0.13, 0.16 - ln)],
               0.013 + rr.uniform(0, 0.006), hairm, tilt=math.radians(90 + a * 30))
    for k in range(9):
        a = (k - 4) / 4
        hair_strand(f"f_hair{k}", head, [(a * 0.12, 0.08, 0.36), (a * 0.13, 0.15, 0.26), (a * 0.12, 0.15, 0.15)], 0.018, hairm)
    # broad flat straw hat, woven rings painted as ink lines
    hat = empty("f_hat", loc=(0, 0.0, 0.405), parent=head)
    brim = obj_add("cyl", "f_brim", loc=(0, 0, 0), scale=(0.5, 0.5, 0.012), mat=straw, parent=hat)
    brim.modifiers.new("bev", "BEVEL").width = 0.006
    obj_add("sphere", "f_crown", loc=(0, 0, 0.01), scale=(0.19, 0.19, 0.12), mat=straw, parent=hat)
    obj_add("torus", "f_band", loc=(0, 0, 0.035), scale=(0.195, 0.195, 0.35), mat=sash, parent=hat, major_radius=1.0, minor_radius=0.08)
    weave = flat("Weave", (0.25, 0.15, 0.07))
    for k in range(5):
        r = 0.24 + k * 0.05
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0018, major_segments=64, minor_segments=4)
        t = bpy.context.active_object
        t.parent = hat
        t.location = (0, 0, 0.0125)
        t.data.materials.append(weave)
    hat.rotation_euler = (math.radians(-9), 0, 0)
    return dict(root=root, head=head, jaw=jaw, mouth=mouth, lids=lids, armR=(fr_sh, fr_el), armL=(fl_sh, fl_el),
                legs=f_legs, coil=coil, pole=pole)


def build_traveller():
    """Young traveller (original design): deep red hooded cloak, dark hair, amber eyes,
    thin scar on the cheek, wrapped bundle on her back."""
    root = empty("Traveller", loc=(0.2, -3.6, 0.06))
    root.rotation_euler = (0, 0, math.pi)
    cloak = toon("TCloak", (0.44, 0.06, 0.06), (0.08, 0.02, 0.035), hi=(0.72, 0.15, 0.10), paint=0.22)
    inner = toon("TInner", (0.20, 0.06, 0.07), (0.05, 0.015, 0.02), paint=0.15)
    skin = toon("TSkin", SKIN_T, SHADOW_SKIN, paint=0.04, brush=0.03)
    lip = toon("TLip", (0.62, 0.26, 0.22), (0.22, 0.07, 0.07), paint=0.03)
    hairm = toon("THair", (0.035, 0.03, 0.035), (0.008, 0.006, 0.01), hi=(0.14, 0.09, 0.09), rim=(0.9, 0.45, 0.25), rim_amt=0.3, paint=0.05)
    wrap = toon("TWrap", (0.76, 0.68, 0.54), (0.23, 0.18, 0.16), paint=0.3)
    inkm = flat("TInk", (0.22, 0.09, 0.07))
    V = [(0, 0, 0.95), (0, 0.0, 1.25), (0, 0, 1.5), (-0.17, 0, 1.45), (0.17, 0, 1.45)]
    E = [(0, 1), (1, 2), (2, 3), (2, 4)]
    R = [(0.17, 0.13), (0.17, 0.12), (0.065, 0.065), (0.075, 0.075), (0.075, 0.075)]
    tboot = toon("TBoot", (0.10, 0.07, 0.06), (0.02, 0.015, 0.015), hi=(0.3, 0.2, 0.15), paint=0.15)
    t_legs = [leg(f"t_leg{s}", root, (0.09 * s, 0, 0.95), 0.44, 0.42, 0.085, 0.062, inner, tboot) for s in (-1, 1)]
    skin_body("t_body", inner, root, V, E, R)
    robe("t_cloak", cloak, root, (0, 0.02, 1.5), 0.13, 0.5, 1.2, folds=15, fold_depth=0.04, flare=0.05, gap=0.2)
    # right arm can reach out (coin toss); left hidden under the cloak
    tr_sh, tr_el = arm("t_armR", root, (0.2, 0, 1.43), (0.03, -0.03, -0.25), (0.0, -0.14, -0.15), 0.05, 0.045,
                       cloak, skin, hand_rot=(20, 0, 0), hand_size=0.85, curl=0.7)
    hand_obj = tr_el
    bundle = obj_add("cyl", "t_bundle", loc=(0.05, 0.28, 1.25), rot=(0, 28, 0), scale=(0.05, 0.05, 0.8), mat=wrap, parent=root)
    for i in range(5):
        obj_add("torus", f"t_tie{i}", loc=(0, 0, -0.7 + i * 0.35), scale=(1.1, 1.1, 1), mat=cloak, parent=bundle,
                major_radius=1.0, minor_radius=0.15)
    coin = obj_add("cyl", "t_coin", loc=(0, 0, 0), rot=(90, 0, 0), scale=(0.05, 0.05, 0.008),
                   mat=toon("Gold", (1.0, 0.72, 0.20), (0.35, 0.18, 0.04), hi=(1, 0.95, 0.6), rim=(1, 0.9, 0.5), rim_amt=0.6, paint=0.0))
    head = empty("t_head", loc=(0, 0, 1.5), parent=root)
    obj_add("cone", "t_neck", loc=(0, 0.01, 0.03), scale=(0.058, 0.055, 0.09), mat=skin, parent=head, radius1=1.0, radius2=0.85)
    sculpt_head("t_face", skin, head, (0, 0, 0.24), size=(0.132, 0.148, 0.18), jaw=0.34, chin=0.045,
                brow=0.05, cheek=0.08, socket=0.07)
    nose("t_nose", skin, head, (0, -0.14, 0.275), length=0.06, width=0.019, bulb=0.95)
    lids = []
    for s in (-1, 1):
        p, lid = eye_with_lid(f"t_eye{s}", head, (0.049 * s, -0.115, 0.262), 0.021, (0.80, 0.46, 0.10), skin, white_mat(f"TW{s}"), flat)
        lid.rotation_euler = (math.radians(-36), 0, math.radians(-10 * s))   # narrowed, determined
        lower_lid(f"t_llid{s}", p, 0.021, skin)
        lids.append(lid)
        for k in range(3):
            hair_strand(f"t_brow{s}{k}", head, [(0.022 * s, -0.142, 0.296 + k * 0.002), (0.052 * s, -0.146, 0.31 + k * 0.002),
                                                 (0.084 * s, -0.128, 0.303 - k * 0.003)], 0.0045, hairm)
        ink_line(f"t_lash{s}", head, [(0.032 * s, -0.135, 0.272), (0.05 * s, -0.139, 0.276), (0.072 * s, -0.128, 0.268)], inkm, 0.0018)
    # thin scar across the left cheek
    ink_line("t_scar", head, [(-0.05, -0.13, 0.235), (-0.068, -0.122, 0.205), (-0.082, -0.11, 0.178)], flat("Scar", (0.5, 0.14, 0.12)), 0.0022)
    jaw, mouth = mouth_rig("t_mouth", head, (0, -0.1255, 0.158), 0.021, lip, flat("TMouthIn", (0.12, 0.03, 0.03)), full=0.4)
    ink_line("t_mouthline", head, [(-0.02, -0.134, 0.161), (-0.006, -0.1365, 0.1585), (0.0, -0.1362, 0.16), (0.006, -0.1365, 0.1585), (0.02, -0.134, 0.161)], inkm, 0.0012)
    # hair: sleek, pulled back from a centre parting into a low bun; two thin strands frame the face
    hair_shell("t_hairmass", head, (0, 0.014, 0.262), (0.143, 0.158, 0.186), hairm, drop=0.85, face_top=0.4, face_w=0.62, flare=0.05)
    ink_line("t_parting", head, [(0, -0.1, 0.43), (0, -0.02, 0.45), (0, 0.06, 0.43)], flat("TPart", (0.15, 0.1, 0.1)), 0.0015)
    for k in range(5):   # combed-back strand lines painted on the hair
        x = (k - 2) * 0.028
        ink_line(f"t_comb{k}", head, [(x * 0.6, -0.11, 0.42), (x, -0.02, 0.44), (x * 1.1, 0.08, 0.4), (x * 0.8, 0.14, 0.3)],
                 flat(f"TComb{k}", (0.12, 0.08, 0.08)), 0.0012)
    ellipsoid("t_bun", head, (0, 0.17, 0.2), (0.055, 0.045, 0.05), hairm)
    for s_ in (-1, 1):
        ribbon(f"t_strand{s_}", head, [(0.07 * s_, -0.12, 0.39), (0.11 * s_, -0.13, 0.3), (0.115 * s_, -0.11, 0.2),
                                       (0.1 * s_, -0.1, 0.12)], 0.006, hairm, tilt=math.radians(80 * s_))
    # hood: soft fabric shell, wide face opening, falling onto the shoulders
    import bmesh as _bm
    me = bpy.data.meshes.new("t_hoodm")
    bm = _bm.new()
    _bm.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    kill = [v for v in bm.verts if v.co.y < -0.2 and -0.55 < v.co.z < 0.55 and abs(v.co.x) < 0.8]
    _bm.ops.delete(bm, geom=kill, context="VERTS")
    for v in bm.verts:
        x, y, z = v.co
        sag = max(0.0, -z) ** 2 * 0.12            # cowl widens a little as it falls onto the shoulders
        peak = max(0.0, z - 0.6) * 0.35 * max(0.0, y)   # soft point at the back-top
        v.co.x = x * (0.235 + sag)
        v.co.y = y * (0.265 + sag) + 0.03 + peak
        v.co.z = (z * 0.3 if z > 0 else z * 0.42) + peak * 0.6
    bm.to_mesh(me)
    bm.free()
    hood = bpy.data.objects.new("t_hood", me)
    bpy.context.collection.objects.link(hood)
    hood.parent = head
    hood.location = (0, 0.012, 0.255)
    me.materials.append(cloak)
    for p in me.polygons:
        p.use_smooth = True
    hood.modifiers.new("sol", "SOLIDIFY").thickness = 0.012
    sd = hood.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = 2
    # drape from the hood down over the shoulders
    # hood drapes onto the shoulders as one soft piece of cloth
    # fabric fold lines on the hood
    for k, (x, y) in enumerate(((-0.12, 0.08), (0.12, 0.08), (0.0, 0.2))):
        ink_line(f"t_hoodfold{k}", head, [(x * 0.8, y - 0.05, 0.5), (x, y, 0.38), (x * 1.2, y + 0.02, 0.18)], inkm, 0.0018)
    return dict(root=root, head=head, jaw=jaw, mouth=mouth, lids=lids, hand=hand_obj, coin=coin, armR=(tr_sh, tr_el),
                legs=t_legs, hood=hood)


# ---------------------------------------------------------------- animation
def blink(lids, frames, rest_deg):
    for lid in lids:
        for fr in frames:
            key(lid, "rotation_euler", fr - 1, (math.radians(rest_deg), 0, 0))
            key(lid, "rotation_euler", fr, (math.radians(-95), 0, 0))
            key(lid, "rotation_euler", fr + 1, (math.radians(rest_deg), 0, 0))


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


def lipsync(rig, line, start_s, amt):
    """Jaw opens with the voice loudness; mouth interior grows with it."""
    jaw, inner = rig
    env = envelope(os.path.join(HERE, "lines", line + ".wav"))
    base = tuple(inner.scale)
    s0 = f(start_s)
    key(jaw, "rotation_euler", s0 - 1, (0, 0, 0))
    key(inner, "scale", s0 - 1, base)
    for i, v in enumerate(env):
        v = v ** 0.8
        key(jaw, "rotation_euler", s0 + i, (math.radians(-amt * v), 0, 0))
        key(inner, "scale", s0 + i, (base[0] * (1 - 0.2 * v), base[1], base[2] * (1 + 3.2 * v)))
    key(jaw, "rotation_euler", s0 + len(env), (0, 0, 0))
    key(inner, "scale", s0 + len(env), base)


def idle(obj, path, base, amp, period, t0, t1, phase=0.0, axis=0):
    """Gentle sine motion added on one axis (breathing / sway)."""
    t = t0
    while t <= t1:
        v = list(base)
        v[axis] += amp * math.sin(2 * math.pi * (t / period) + phase)
        key(obj, path, f(t), tuple(v))
        t += period / 4


def eye_darts(eyes, times, seed=1):
    import random
    rnd = random.Random(seed)
    for t in times:
        dx, dz = rnd.uniform(-8, 8), rnd.uniform(-4, 4)
        for e in eyes:
            key(e, "rotation_euler", f(t), (math.radians(dz), 0, math.radians(dx)), "CONSTANT")


def R(*deg):
    return tuple(math.radians(d) for d in deg)


def keys(o, path, seq, interp="BEZIER"):
    """seq: list of (time_s, value)."""
    for t, v in seq:
        key(o, path, f(t), v, interp)


def walk(legs, t0, t1, step=0.55, swing=24, phase=0.0):
    """Alternating hip/knee walk cycle between t0 and t1, ends standing straight."""
    (hl, kl), (hr, kr) = legs
    t = t0
    i = 0
    while t < t1:
        a = swing if i % 2 == 0 else -swing
        key(hl, "rotation_euler", f(t), R(a, 0, 0))
        key(hr, "rotation_euler", f(t), R(-a, 0, 0))
        key(kl, "rotation_euler", f(t + step / 2), R(-30 if a < 0 else -8, 0, 0))
        key(kr, "rotation_euler", f(t + step / 2), R(-30 if a > 0 else -8, 0, 0))
        t += step
        i += 1
    for o in (hl, hr, kl, kr):
        key(o, "rotation_euler", f(t1), R(0, 0, 0))


def pose_legs(legs, t, hip, knee, interp="BEZIER"):
    for hp, kn in legs:
        key(hp, "rotation_euler", f(t), R(hip, 0, 0), interp)
        key(kn, "rotation_euler", f(t), R(knee, 0, 0), interp)


def splash(at, t):
    """Expanding rings + droplets where something hits the water."""
    ringm = flat("SplashRing", (0.75, 0.55, 0.42), 1.2)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=48, minor_segments=4)
        r = bpy.context.active_object
        r.name = f"ring{k}"
        r.data.materials.append(ringm)
        r.location = (at[0], at[1], -0.585)
        keys(r, "scale", [(0, (0.001, 0.001, 0.001)), (t + k * 0.12 - 0.01, (0.001, 0.001, 0.001))], "CONSTANT")
        keys(r, "scale", [(t + k * 0.12, (0.05, 0.05, 1)), (t + 1.6 + k * 0.2, (0.9 + k * 0.4, 0.9 + k * 0.4, 1))])
    dropm = flat("Drop", (0.85, 0.7, 0.55), 1.5)
    import random
    rnd = random.Random(11)
    for k in range(9):
        d = obj_add("sphere", f"drop{k}", loc=at, scale=(0.012, 0.012, 0.02), mat=dropm)
        ang = rnd.uniform(0, 2 * math.pi)
        sp = rnd.uniform(0.15, 0.35)
        h = rnd.uniform(0.25, 0.6)
        keys(d, "location", [(0, (at[0], at[1], -3)), (t - 0.01, (at[0], at[1], -3))], "CONSTANT")
        keys(d, "location", [(t, (at[0], at[1], -0.58)),
                             (t + 0.25, (at[0] + math.cos(ang) * sp, at[1] + math.sin(ang) * sp, -0.58 + h)),
                             (t + 0.55, (at[0] + math.cos(ang) * sp * 2, at[1] + math.sin(ang) * sp * 2, -0.7))])


def animate(ferry, trav, boat):
    F, T = ferry, trav
    froot, fhead, flids = F["root"], F["head"], F["lids"]
    troot, thead, tlids, coin = T["root"], T["head"], T["lids"], T["coin"]
    fR_sh, fR_el = F["armR"]       # +x side arm (his left)
    fL_sh, fL_el = F["armL"]
    tR_sh, tR_el = T["armR"]
    feyes = [bpy.data.objects["f_eye-1"], bpy.data.objects["f_eye1"]]
    teyes = [bpy.data.objects["t_eye-1"], bpy.data.objects["t_eye1"]]
    sc = bpy.context.scene

    # ================= TRAVELLER =================
    # walks the length of the dock and stops in front of him
    keys(troot, "location", [(0.0, (0.0, -6.2, 0.06)), (0.4, (0.0, -6.2, 0.06)), (4.0, (0.0, 0.3, 0.06))])
    key(troot, "rotation_euler", f(0), R(0, 0, 180))
    for i in range(7):  # body sway while walking
        key(troot, "rotation_euler", f(0.4 + i * 0.55), R(0, 2.5 if i % 2 else -2.5, 180))
    key(troot, "rotation_euler", f(4.1), R(0, 0, 180))
    walk(T["legs"], 0.4, 4.0)
    # head acting
    keys(thead, "rotation_euler", [(0, R(4, 0, 0)), (4.0, R(-2, 0, -4)), (4.6, R(-4, 0, 0)), (6.4, R(-2, 0, 3)),
                                   (9.0, R(-3, 0, 5)), (12.8, R(-6, 0, 2)), (13.6, R(6, 0, -3)),
                                   (15.4, R(10, 0, -8)), (16.3, R(-3, 0, 0)), (17.8, R(-1, 0, 4)),
                                   (20.5, R(2, 0, -5)), (22.6, R(-8, 0, 5)), (23.8, R(-3, 0, -2)), (24.7, R(-6, 0, 0)),
                                   (26.4, R(-2, 0, 12)), (27.5, R(-4, 0, -6))])
    # breathing
    t = 4.0
    while t < 29.0:
        key(troot, "scale", f(t), (1, 1, 1))
        key(troot, "scale", f(t + 1.6), (1, 1, 1.006))
        t += 3.2
    # eyes narrow before the coin, relax after
    for lid in tlids:
        keys(lid, "rotation_euler", [(12.9, R(-36, 0, 0)), (13.3, R(-50, 0, 0)), (15.8, R(-50, 0, 0)), (16.4, R(-38, 0, 0))])
    # reach into the cloak, take the coin, flick it
    keys(tR_sh, "rotation_euler", [(13.6, R(0, 0, 0)), (13.85, R(-35, 0, -25)), (14.15, R(-35, 0, -25)),
                                   (14.3, R(-45, 0, -10)), (14.5, R(-80, 0, 0)), (14.9, R(-60, 0, 0)), (15.6, R(0, 0, 0))])
    keys(tR_el, "rotation_euler", [(13.6, R(0, 0, 0)), (13.85, R(-95, 0, 0)), (14.15, R(-95, 0, 0)),
                                   (14.3, R(-115, 0, 0)), (14.5, R(-15, 0, 0)), (15.6, R(0, 0, 0))])
    # pushes the hood back at the line about not coming back
    hood = T["hood"]
    keys(hood, "rotation_euler", [(23.4, R(0, 0, 0)), (24.0, R(-32, 0, 0))])
    keys(hood, "location", [(23.4, tuple(hood.location)), (24.0, (hood.location[0], hood.location[1] + 0.07, hood.location[2] - 0.03))])
    keys(tR_sh, "rotation_euler", [(23.2, R(0, 0, 0)), (23.55, R(-150, 0, -20)), (24.0, R(-150, 0, -5)), (24.5, R(0, 0, 0))])
    keys(tR_el, "rotation_euler", [(23.2, R(0, 0, 0)), (23.55, R(-60, 0, 0)), (24.5, R(0, 0, 0))])
    # walks to the edge of the dock and steps down into the boat
    keys(troot, "location", [(28.0, (0.0, 0.3, 0.06)), (29.4, (1.2, 0.6, 0.06))])
    keys(troot, "rotation_euler", [(28.0, R(0, 0, 180)), (28.4, R(0, 0, 100)), (29.4, R(0, 0, 95))])
    walk(T["legs"], 28.0, 29.4)
    pose_legs(T["legs"], 29.6, 0, 0)
    pose_legs(T["legs"], 29.85, -35, -40)     # step down
    pose_legs(T["legs"], 30.3, 0, 0)
    keys(troot, "location", [(29.6, (1.2, 0.6, 0.06)), (30.0, (1.95, 0.85, 0.05)), (30.3, (2.5, 1.1, -0.28))])

    # ================= FERRYMAN =================
    # seated on the crate, coiling rope, turned toward the mooring post
    pose_legs(F["legs"], 0, -85, 85, "CONSTANT")
    pose_legs(F["legs"], 27.2, -85, 85)
    keys(froot, "rotation_euler", [(0, R(0, 0, 35)), (6.4, R(0, 0, 35)), (7.2, R(0, 0, 10)), (25.5, R(0, 0, 10))])
    keys(fhead, "rotation_euler", [(0, R(22, 0, 0)), (6.3, R(22, 0, 0)), (7.0, R(-3, 0, -32)), (9.0, R(-1, 0, -36)),
                                   (11.4, R(-4, 0, -30)), (12.4, R(16, 0, 0)), (15.2, R(16, 0, 0)),
                                   (15.7, R(30, 0, -40)), (16.3, R(-2, 0, -32)), (17.9, R(-2, 0, -32)),
                                   (18.3, R(28, 0, -40)), (18.8, R(-3, 0, -32)), (20.6, R(-2, 0, 25)),
                                   (21.8, R(-4, 0, -28)), (24.7, R(-4, 0, -30)), (25.3, R(14, 0, -36))])
    # coiling motion: both arms circle, coil turns
    coil = F["coil"]
    for t0_, t1_ in ((0.0, 6.6), (12.4, 15.2)):
        t = t0_
        k = 0
        while t < t1_:
            a = 8 if k % 2 == 0 else -6
            key(fR_sh, "rotation_euler", f(t), R(-12 + a, 0, 10))
            key(fL_sh, "rotation_euler", f(t), R(-12 - a, 0, -10))
            key(fR_el, "rotation_euler", f(t), R(-62 + a, 0, 0))
            key(fL_el, "rotation_euler", f(t), R(-62 - a, 0, 0))
            t += 0.35
            k += 1
        keys(coil, "rotation_euler", [(t0_, R(20, 0, 0)), (t1_, R(20, 0, 200))])
    for arm_ in (fR_sh, fL_sh, fR_el, fL_el):
        key(arm_, "rotation_euler", f(7.0), R(-20, 0, 0) if arm_ in (fR_sh, fL_sh) else R(-45, 0, 0))
        key(arm_, "rotation_euler", f(12.2), R(-20, 0, 0) if arm_ in (fR_sh, fL_sh) else R(-45, 0, 0))
        key(arm_, "rotation_euler", f(15.4), R(-20, 0, 0) if arm_ in (fR_sh, fL_sh) else R(-45, 0, 0))
    # points across the river
    keys(fR_sh, "rotation_euler", [(20.4, R(-20, 0, 0)), (20.9, R(-70, -45, 0)), (21.9, R(-70, -45, 0)), (22.4, R(-20, 0, 0))])
    keys(fR_el, "rotation_euler", [(20.4, R(-45, 0, 0)), (20.9, R(-10, 0, 0)), (22.4, R(-45, 0, 0))])
    # exhale
    keys(froot, "scale", [(24.7, (1, 1, 1)), (25.0, (1, 1, 1.02)), (25.5, (1, 1, 0.99)), (25.6, (1, 1, 1))])
    # leans down, picks up the coin, flicks it into the river
    keys(froot, "rotation_euler", [(25.6, R(0, 0, 10)), (25.95, R(64, 0, -22)), (26.15, R(64, 0, -22)), (26.4, R(0, 0, 10))])
    keys(fL_sh, "rotation_euler", [(25.6, R(-20, 0, 0)), (25.95, R(-30, 0, 15)), (26.15, R(-30, 0, 15)),
                                   (26.35, R(-120, 20, 0)), (26.5, R(-80, -10, 30)), (26.9, R(-20, 0, 0))])
    keys(fL_el, "rotation_euler", [(25.6, R(-45, 0, 0)), (25.95, R(0, 0, 0)), (26.35, R(-70, 0, 0)), (26.5, R(-5, 0, 0)), (26.9, R(-45, 0, 0))])
    # stands up, then gestures to the boat
    keys(froot, "location", [(27.2, (0.7, 1.75, 0.18)), (27.5, (0.7, 1.62, 0.3)), (28.0, (0.7, 1.6, 0.55))])
    keys(froot, "rotation_euler", [(27.2, R(0, 0, 10)), (27.5, R(25, 0, 10)), (28.0, R(0, 0, 10))])
    pose_legs(F["legs"], 27.5, -50, 60)
    pose_legs(F["legs"], 28.0, 0, 0)
    keys(fR_sh, "rotation_euler", [(28.1, R(-20, 0, 0)), (28.5, R(-35, -65, 0)), (29.2, R(-35, -65, 0)), (29.5, R(-10, 0, 0))])
    keys(fR_el, "rotation_euler", [(28.1, R(-45, 0, 0)), (28.5, R(-15, 0, 0)), (29.5, R(-10, 0, 0))])
    keys(fhead, "rotation_euler", [(27.4, R(-4, 0, -30)), (28.4, R(-2, 0, 30)), (29.2, R(-4, 0, -20))])
    # cut: he is in the boat at the stern with the pole
    key(froot, "location", f(29.6) - 1, (0.7, 1.6, 0.55), "CONSTANT")
    key(froot, "location", f(29.6), (2.55, -0.8, -0.26), "CONSTANT")
    key(froot, "rotation_euler", f(29.6) - 1, R(0, 0, 10), "CONSTANT")
    key(froot, "rotation_euler", f(29.6), R(0, 0, 160), "CONSTANT")
    pole_dock = bpy.data.objects["pole_dock"]
    keys(pole_dock, "hide_render", [(0, False), (29.5, False), (29.6, True)], "CONSTANT")
    push = obj_add("cyl", "push_pole", loc=(0, 0, -5), scale=(0.022, 0.022, 1.9), mat=wood_like(dark=True))
    keys(push, "location", [(0, (0, 0, -9)), (29.5, (0, 0, -9))], "CONSTANT")
    keys(push, "location", [(29.6, (2.2, -1.0, 0.35)), (30.6, (2.2, -1.0, 0.35)), (31.0, (2.0, -0.9, 0.3)), (31.5, (2.3, -0.4, 0.35))])
    keys(push, "rotation_euler", [(29.6, R(0, -25, 0)), (30.6, R(-10, -38, 0)), (31.0, R(-14, -44, 0)), (31.5, R(-5, -20, 0))])
    keys(fR_sh, "rotation_euler", [(29.6, R(-60, -10, 0)), (31.0, R(-70, -25, 0)), (31.5, R(-50, 0, 0))])
    keys(fL_sh, "rotation_euler", [(29.6, R(-50, 0, 0)), (31.0, R(-65, 0, 0))])

    # ================= COIN =================
    coin.parent = None
    hid = (0.0, 0.0, -9.0)

    def attach(obj, hand_obj, t_on, t_off, local=(0, -0.03, -0.05)):
        """Obj rides in the hand between t_on and t_off (Child Of constraint)."""
        c = obj.constraints.new("CHILD_OF")
        c.target = hand_obj
        c.inverse_matrix.identity()
        for fr_, v in ((f(t_on) - 1, 0.0), (f(t_on), 1.0), (f(t_off), 1.0), (f(t_off) + 1, 0.0)):
            c.influence = v
            obj.keyframe_insert('constraints["%s"].influence' % c.name, frame=fr_)
        for fc in _fcurves(obj.animation_data):
            if fc.data_path == 'constraints["%s"].influence' % c.name:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        key(obj, "location", f(t_on), local, "CONSTANT")
        key(obj, "location", f(t_off), local, "CONSTANT")

    def hand_pos(hand_obj, t):
        sc.frame_set(f(t))
        return tuple(hand_obj.matrix_world.translation)

    hand_t = bpy.data.objects["t_armR_hand"]
    hand_f = bpy.data.objects["f_armL_hand"]
    reach = hand_pos(hand_f, 26.05)
    rest = (reach[0], reach[1], 0.07)
    keys(coin, "location", [(0, hid), (13.9, hid)], "CONSTANT")
    attach(coin, hand_t, 14.0, 14.45)
    rel = hand_pos(hand_t, 14.5)
    keys(coin, "location", [(14.5, rel), (14.85, ((rel[0] + rest[0]) / 2, (rel[1] + rest[1]) / 2, 1.95)),
                            (15.3, (rest[0] - 0.06, rest[1] - 0.08, 0.07)), (15.45, (rest[0] - 0.04, rest[1] - 0.05, 0.18)),
                            (15.6, (rest[0] - 0.02, rest[1] - 0.02, 0.07)), (16.6, rest), (25.95, rest)])
    keys(coin, "rotation_euler", [(14.0, R(90, 0, 0)), (14.5, R(90, 0, 0)), (15.3, R(90 + 1080, 0, 0)),
                                  (15.6, R(90 + 1170, 0, 30)), (16.2, R(90 + 1170, 20, 400)), (16.6, R(0, 0, 520)),
                                  (25.95, R(0, 0, 520))])
    # where his hand gets to when he reaches down: put the coin there
    attach(coin, hand_f, 26.1, 26.45)
    rel2 = hand_pos(hand_f, 26.5)
    keys(coin, "location", [(26.5, rel2), (26.7, (-0.6, 2.2, 1.6)), (26.95, (-1.9, 2.6, -0.58))])
    keys(coin, "location", [(26.97, hid)], "CONSTANT")
    keys(coin, "rotation_euler", [(26.1, R(0, 0, 520)), (26.5, R(0, 0, 520)), (26.95, R(900, 0, 520))])
    splash((-1.9, 2.6, -0.58), 26.97)
    print("COIN REACH", [round(v, 2) for v in reach], "release", [round(v, 2) for v in rel], [round(v, 2) for v in rel2])

    # ================= BOAT =================
    t = 0.0
    i = 0
    while t <= END_S:
        key(boat, "rotation_euler", f(t), R(1.4 * math.sin(i * 1.3), 1.8 * math.sin(i * 0.9), 0))
        t += 0.5
        i += 1
    keys(boat, "rotation_euler", [(30.0, R(0, 0, 0)), (30.3, R(0, -7, 0)), (30.6, R(0, 4, 0)), (31.0, R(0, -2, 0))])
    keys(boat, "location", [(0, (2.55, 0.6, -0.45)), (31.0, (2.55, 0.6, -0.45)), (35.0, (3.4, 9.5, -0.45))])
    keys(boat, "rotation_euler", [(31.0, R(0, 0, 0)), (35.0, R(1, -1, -6))])
    # both ride along with the boat after they board
    for r, t_on, local_loc, local_rot in ((froot, 29.6, (0, -1.4, 0.19), R(0, 0, 180)), (troot, 30.45, (-0.05, 0.5, 0.17), R(0, 0, 175))):
        c = r.constraints.new("CHILD_OF")
        c.target = boat
        c.inverse_matrix.identity()
        c.influence = 0
        r.keyframe_insert('constraints["%s"].influence' % c.name, frame=f(t_on) - 1)
        c.influence = 1
        r.keyframe_insert('constraints["%s"].influence' % c.name, frame=f(t_on))
        for fc in _fcurves(r.animation_data):
            if fc.data_path == 'constraints["%s"].influence' % c.name:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        key(r, "location", f(t_on), local_loc, "CONSTANT")
        key(r, "rotation_euler", f(t_on), local_rot, "CONSTANT")
    # pole in the boat follows the boat after the push
    # ================= WORLD LIFE =================
    sun = bpy.data.objects["Sun"]
    keys(sun, "location", [(0, (18, 95, 5.5)), (35, (18, 95, 1.2))], "LINEAR")
    L = bpy.data.objects["LanternLight"]
    import random
    rnd = random.Random(5)
    t = 0.0
    while t <= END_S:
        L.data.energy = 450 * rnd.uniform(0.8, 1.15)
        L.data.keyframe_insert("energy", frame=f(t))
        t += 1 / FPS * 2
    lp = bpy.data.objects["lantern_piv"]
    t = 0.0
    while t <= END_S:
        key(lp, "rotation_euler", f(t), R(3 * math.sin(t * 1.7), 2 * math.sin(t * 1.1), 0))
        t += 0.5
    for i in range(5):
        b = bpy.data.objects[f"bird{i}"]
        x0 = -30 + i * 1.6
        keys(b, "location", [(0, (x0, 70 + i, 14 + (i % 2) * 1.2)), (35, (x0 + 55, 70 + i, 15 + (i % 2) * 1.2))], "LINEAR")
        for s_ in (-1, 1):
            w = bpy.data.objects[f"bwing{i}{s_}"]
            t = 0.0
            k = 0
            while t <= END_S:
                key(w, "rotation_euler", f(t), R(0, 90 * s_ + (25 if k % 2 else -25) * s_, 0))
                t += 0.25
                k += 1

    # ================= FACES =================
    blink(flids, [f(t) for t in (3.0, 8.4, 10.9, 17.2, 19.9, 23.1, 28.9)], -22)
    blink(tlids, [f(t) for t in (5.2, 7.9, 11.6, 19.5, 21.6, 26.0)], -36)
    eye_darts(feyes, [7.2, 8.6, 10.0, 11.2, 16.4, 17.5, 19.2, 20.2, 22.0, 24.9, 28.5], seed=3)
    eye_darts(teyes, [4.3, 5.6, 7.0, 8.8, 10.2, 11.9, 16.8, 18.0, 19.8, 21.2, 24.4, 27.0], seed=7)
    for line, who, t in LINES:
        lipsync((F["jaw"], F["mouth"]) if who == "ferry" else (T["jaw"], T["mouth"]), line, t, 14 if who == "ferry" else 16)


def _anchor(spec, t):
    """spec: ("w", (x,y,z)) world point, or (obj_name, frame_obj_name, (dx,dy,dz)) offset in the
    frame object's orientation from the obj's world position, evaluated at time t."""
    from mathutils import Vector
    if spec[0] == "w":
        return tuple(spec[1])
    sc = bpy.context.scene
    sc.frame_set(f(t))
    o = bpy.data.objects[spec[0]]
    fr = bpy.data.objects[spec[1]]
    rot = fr.matrix_world.to_3x3().normalized()
    p = o.matrix_world.translation + rot @ Vector(spec[2])
    return tuple(p)


def build_cameras():
    O = bpy.data.objects
    FH = empty("f_focus", loc=(0, -0.15, 0.29), parent=O["f_head"])   # eye-level focus points
    TH = empty("t_focus", loc=(0, -0.12, 0.27), parent=O["t_head"])
    coin, boat = O["t_coin"], O["Boat"]
    obj_add("cyl", "post_push", loc=(1.5, -0.6, -0.5), scale=(0.13, 0.13, 1.0), mat=wood_like(dark=True))
    TE, FE = 0.27, 0.29          # eye height above the head pivot
    FHd, THd = ("f_head", "Ferryman"), ("t_head", "Traveller")
    # name: (lens, cam_start, cam_end, look_start, look_end, focus, fstop, track_obj)
    S = {
        "s01_est": (28, ("w", (-4.2, -8.6, 2.6)), ("w", (-3.8, -7.9, 2.4)), ("w", (0.4, 0.0, 0.9)), ("w", (0.4, 0.3, 0.9)), O["Ferryman"], 8.0, None),
        "s02_rope": (55, ("w", (0.2, 3.5, 1.45)), ("w", (0.25, 3.45, 1.43)), ("w", (0.95, 2.4, 1.6)), ("w", (0.95, 2.4, 1.6)), O["lantern"], 2.0, None),
        "s03_boots": (28, ("w", (0.3, 1.25, 0.12)), ("w", (0.3, 1.25, 0.12)), ("Traveller", "Traveller", (0, 0, 0.3)),
                      ("Traveller", "Traveller", (0, 0, 0.25)), O["Traveller"], 2.8, None),
        "s04_trav": (70, (*THd, (0.22, -1.6, TE)), (*THd, (0.16, -1.3, TE)), (*THd, (0, 0, TE - 0.02)), (*THd, (0, 0, TE - 0.02)), TH, 1.8, None),
        "s05_ferry_up": (60, ("f_head", "f_head", (-0.2, -1.2, 0.0)), ("f_head", "f_head", (-0.18, -1.1, 0.02)), (*FHd, (0, 0, FE)), (*FHd, (0, 0, FE)), FH, 1.8, None),
        "s06_ots": (45, (*THd, (-0.24, 0.42, TE + 0.06)), (*THd, (-0.2, 0.36, TE + 0.05)), (*FHd, (0, 0, FE - 0.05)), (*FHd, (0, 0, FE - 0.05)), FH, 2.0, None),
        "s07_sun": (135, ("w", (-1.0, -1.0, 1.2)), ("w", (-1.0, -0.9, 1.2)), ("w", (18, 95, 4.2)), ("w", (18, 95, 3.6)), O["Sun"], 8.0, None),
        "s08_ferry": (70, ("f_head", "f_head", (0.3, -1.5, FE - 0.05)), ("f_head", "f_head", (0.26, -1.35, FE - 0.05)), (*FHd, (0, 0, FE - 0.03)), (*FHd, (0, 0, FE - 0.03)), FH, 1.6, None),
        "s09_eyes": (135, (*THd, (0.0, -1.05, TE + 0.03)), (*THd, (0.0, -0.95, TE + 0.03)), (*THd, (0, -0.1, TE + 0.03)), (*THd, (0, -0.1, TE + 0.03)), TH, 1.4, None),
        "s10_hand": (50, ("Traveller", "Traveller", (0.6, -0.85, 1.4)), ("Traveller", "Traveller", (0.55, -0.8, 1.42)),
                     ("Traveller", "Traveller", (0.12, -0.22, 1.42)), ("Traveller", "Traveller", (0.12, -0.25, 1.5)), coin, 2.0, None),
        "s11_flick": (35, ("w", (1.4, 0.35, 1.1)), ("w", (1.45, 0.9, 0.6)), None, None, coin, 2.8, coin),
        "s12_land": (85, ("t_coin", "Traveller", (0.35, 0.45, 0.05)), ("t_coin", "Traveller", (0.33, 0.43, 0.05)), None, None, coin, 2.0, coin),
        "s13_trav": (80, (*THd, (-0.25, -1.35, TE)), (*THd, (-0.2, -1.2, TE)), (*THd, (0, 0, TE - 0.02)), (*THd, (0, 0, TE - 0.02)), TH, 1.8, None),
        "s14_pov": (45, ("w", (1.25, 1.05, 1.0)), ("w", (1.23, 1.03, 0.97)), None, None, coin, 2.5, None),
        "s15_ferry": (75, ("f_head", "f_head", (-0.3, -1.6, FE)), ("f_head", "f_head", (-0.25, -1.4, FE)), (*FHd, (0, 0, FE - 0.03)), (*FHd, (0, 0, FE - 0.03)), FH, 1.6, None),
        "s16_profile": (30, ("w", (-3.0, 2.7, 1.2)), ("w", (-2.8, 2.6, 1.25)), ("w", (0.35, 1.0, 1.3)), ("w", (0.4, 1.05, 1.3)), FH, 5.6, None),
        "s17_ecu": (85, (*THd, (0.04, -0.95, TE)), (*THd, (0.03, -0.75, TE)), (*THd, (0, 0, TE - 0.01)), (*THd, (0, 0, TE - 0.01)), TH, 1.6, None),
        "s18_react": (90, ("f_head", "f_head", (0.08, -1.05, FE)), ("f_head", "f_head", (0.08, -0.92, FE)), (*FHd, (0, 0, FE - 0.02)), (*FHd, (0, 0, FE - 0.02)), FH, 1.5, None),
        "s19_pickup": (35, ("t_coin", "Traveller", (0.62, 0.25, 0.14)), ("t_coin", "Traveller", (0.6, 0.25, 0.2)), None, None, coin, 2.2, None),
        "s20_toss": (30, ("w", (-2.6, 3.6, -0.35)), ("w", (-2.65, 3.7, -0.38)), ("w", (-1.6, 2.4, 0.3)), ("w", (-1.7, 2.5, 0.0)), O["drop0"], 4.0, None),
        "s21_stand": (40, ("Ferryman", "Ferryman", (1.6, 0.1, 1.0)), ("Ferryman", "Ferryman", (1.45, 0.0, 1.15)),
                      ("Ferryman", "Ferryman", (0, 0, 0.9)), ("Ferryman", "Ferryman", (0, 0, 1.2)), FH, 2.8, None),
        "s22_step": (24, ("w", (1.5, -1.9, 0.2)), ("w", (1.52, -1.85, 0.2)), ("w", (2.3, 1.0, 0.0)), ("w", (2.4, 1.1, -0.05)), O["Traveller"], 3.0, None),
        "s23_push": (40, ("w", (2.7, -1.5, 0.6)), ("w", (2.72, -1.45, 0.6)), ("w", (1.6, -0.65, 0.05)), ("w", (1.62, -0.6, 0.05)), O["post_push"], 2.8, None),
        "s24_away": (38, ("w", (-1.8, -4.5, 0.9)), ("w", (-1.3, -5.5, 3.2)), None, None, boat, 8.0, boat),
    }
    sc = bpy.context.scene
    made = {}
    for name, t0, t1 in SHOTS:
        lens, c0, c1, l0, l1, focus, fst, track = S[name]
        t1e = t1 - 1.0 / FPS      # last frame of this shot
        p0, p1 = _anchor(c0, t0), _anchor(c1, t1e)
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.dof.use_dof = True
        cd.dof.focus_object = focus
        cd.dof.aperture_fstop = fst
        cam = bpy.data.objects.new(name, cd)
        bpy.context.collection.objects.link(cam)
        keys(cam, "location", [(t0, p0), (t1e, p1)], "LINEAR")
        if name in ("s14_pov", "s19_pickup"):
            track = coin
        if track is None:
            tgt = empty(name + "_tgt", loc=_anchor(l0, t0))
            keys(tgt, "location", [(t0, _anchor(l0, t0)), (t1e, _anchor(l1, t1e))], "LINEAR")
        else:
            tgt = track
        tc = cam.constraints.new("TRACK_TO")
        tc.target = tgt
        m = sc.timeline_markers.new(name, frame=f(t0))
        m.camera = cam
        made[name] = cam
    # check-only camera: close on the traveller's coin hand (not used in the film)
    if "HANDCHECK" in os.environ:
        hc = bpy.data.objects.new("handcheck", bpy.data.cameras.new("handcheck"))
        bpy.context.collection.objects.link(hc)
        hc.data.lens = 60
        hc.location = _anchor(("t_armR_hand", "Traveller", (0.25, -0.35, -0.05)), 14.1)
        tc = hc.constraints.new("TRACK_TO")
        tc.target = O["t_armR_hand"]
        for m_ in list(sc.timeline_markers):
            sc.timeline_markers.remove(m_)
        sc.camera = hc
        return
    sc.camera = made["s01_est"]
    sc.frame_set(1)


def add_life():
    """Secondary motion everywhere: handheld cameras, wind in cloth/hair/reeds, moving water, drifting motes."""
    O = bpy.data.objects
    sc = bpy.context.scene
    # wind: an empty drifting through space drives displacement textures
    wind = empty("Wind", loc=(0, 0, 0))
    keys(wind, "location", [(0, (0, 0, 0)), (END_S, (3.5, 1.2, 0.6))], "LINEAR")
    tex = bpy.data.textures.new("WindTex", "CLOUDS")
    tex.noise_scale = 0.35
    tex.noise_depth = 2

    def wind_mod(o, strength):
        m = o.modifiers.new("wind", "DISPLACE")
        if m is None:      # curves (hair, reeds) can't take a displace modifier
            return
        m.texture = tex
        m.texture_coords = "OBJECT"
        m.texture_coords_object = wind
        m.strength = strength
        m.mid_level = 0.5

    for o in O:
        n = o.name
        if o.type not in ("MESH", "CURVE"):
            continue
        if n in ("t_cloak", "t_hoodfall", "f_robe"):
            wind_mod(o, 0.03)
        elif n.startswith(("t_fringe", "t_lock", "f_beard", "f_hair", "f_mous")):
            wind_mod(o, 0.012)
        elif n.startswith("reed"):
            wind_mod(o, 0.12)
        elif n.startswith(("mist",)):
            wind_mod(o, 0.6)
    # water: noise coordinates follow the wind empty -> the surface pattern flows
    wm = bpy.data.materials.get("Water")
    if wm:
        for nd in wm.node_tree.nodes:
            if nd.bl_idname == "ShaderNodeTexCoord":
                nd.object = wind
    # handheld feel on every camera
    for o in O:
        if o.type == "CAMERA" and o.animation_data and o.animation_data.action:
            for fc in _fcurves(o.animation_data):
                if fc.data_path == "location":
                    md = fc.modifiers.new("NOISE")
                    md.scale = 18 + fc.array_index * 4
                    md.strength = 0.006 if o.data.lens < 60 else 0.004
                    md.phase = fc.array_index * 7.0 + len(o.name)
    # character lighting: warm side key + cool back rim on each head (follows the character)
    for head_name, root_name in (("f_head", "Ferryman"), ("t_head", "Traveller")):
        head = O[head_name]
        for nm, loc, col, energy, size in (("key", (0.9, -0.7, 0.55), (1.0, 0.62, 0.32), 90, 35),
                                           ("rim", (-0.5, 0.8, 0.45), (0.35, 0.7, 0.9), 40, 50)):
            ld = bpy.data.lights.new(f"{head_name}_{nm}", "SPOT")
            ld.energy = energy
            ld.color = col
            ld.spot_size = math.radians(size)
            ld.spot_blend = 0.6
            ld.shadow_soft_size = 0.1
            lo = bpy.data.objects.new(f"{head_name}_{nm}", ld)
            sc.collection.objects.link(lo)
            lo.parent = head
            lo.location = (loc[0], loc[1], loc[2] + 0.27)
            tc = lo.constraints.new("TRACK_TO")
            tc.target = head
    # dust motes / embers drifting in the lantern light
    mote = flat("Mote", (1.0, 0.75, 0.4), 4.0)
    import random
    rnd = random.Random(21)
    for i in range(28):
        p = (0.95 + rnd.uniform(-1.2, 1.2), 2.2 + rnd.uniform(-1.4, 1.0), 1.0 + rnd.uniform(-0.6, 1.0))
        d = obj_add("sphere", f"mote{i}", loc=p, scale=(0.006, 0.006, 0.006), mat=mote)
        d.visible_shadow = False
        keys(d, "location", [(0, p), (END_S, (p[0] + rnd.uniform(0.3, 0.9), p[1] + rnd.uniform(-0.3, 0.3), p[2] + rnd.uniform(0.2, 0.7)))], "LINEAR")
        for fc in _fcurves(d.animation_data):
            md = fc.modifiers.new("NOISE")
            md.scale = 25
            md.strength = 0.25
            md.phase = i * 3.1 + fc.array_index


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
    ap.add_argument("--animatic", action="store_true", help="very fast blocking check (Workbench, flat colours)")
    ap.add_argument("--probe", help="comma list of times: print key object positions and exit")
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
    add_life()
    setup_render(a.test)
    if a.probe:
        scp = bpy.context.scene
        scp.frame_set(f(14.1))
        hp = bpy.data.objects["t_armR_hand"].matrix_world.translation
        dg = bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type in ("MESH", "CURVE") and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("TCloak"):
                oe = o.evaluated_get(dg)
                bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
                lo = [min(v[i] for v in bb) for i in range(3)]
                hi = [max(v[i] for v in bb) for i in range(3)]
                if all(lo[i] - 0.3 < hp[i] < hi[i] + 0.3 for i in range(3)):
                    print("CLOAKNEAR", o.name, [round(x, 2) for x in lo], [round(x, 2) for x in hi])
        scp.frame_set(f(4.5))
        hh = bpy.data.objects["t_head"]
        for o in bpy.data.objects:
            p_, chain = o.parent, []
            while p_ is not None:
                chain.append(p_.name)
                p_ = p_.parent
            if "t_head" in chain and o.type in ("MESH", "CURVE"):
                lp = hh.matrix_world.inverted() @ o.matrix_world.translation
                if lp.y < -0.08 and 0.0 < lp.z < 0.24:
                    print("NEAR", o.name, tuple(round(v, 3) for v in lp))
        for tt in map(float, a.probe.split(",")):
            scp.frame_set(f(tt))
            for nm in ("Ferryman", "f_head", "Traveller", "t_head", "t_coin", "Boat", "t_armR_hand", "f_armL_hand", "f_armR_hand"):
                o = bpy.data.objects[nm]
                print("PROBE", tt, nm, tuple(round(v, 2) for v in o.matrix_world.translation))
            print("PROBE", tt, "camera", scp.camera.name if scp.camera else None, tuple(round(v, 2) for v in scp.camera.matrix_world.translation))
        return
    if a.animatic:
        sc0 = bpy.context.scene
        sc0.render.engine = "BLENDER_WORKBENCH"
        sc0.render.resolution_percentage = 40
        sc0.render.use_freestyle = False
        sh = sc0.display.shading
        sh.light = "STUDIO"
        sh.color_type = "MATERIAL"
        sh.show_shadows = True
        sh.show_cavity = False
        sc0.display.render_aa = "FXAA"
        sc0.view_settings.view_transform = "Standard"
        if hasattr(sc0, "compositing_node_group"):
            sc0.compositing_node_group = None
        else:
            sc0.use_nodes = False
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
