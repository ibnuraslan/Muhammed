"""ENV-01 — The imperial throne room (Film 002 — The Dead Emperor). Hero set for scenes 01, 02, 10, 11, 12.

build(sc) creates the whole room procedurally in the studio's painted look (lib/look + lib/style):
  * a basilica-plan hall: inner 18 m wide x 60 m long, a 9 m nave under a barrel vault (crown ~22.6 m)
    carried on two rows of eight monolithic columns (Byzantine impost capitals) with a round-arched
    arcade, dark side aisles under lower ceilings, a clerestory of tall narrow windows
  * the throne bay (y 48..60): a great transverse arch on square piers, SEVEN broad steps up to a stone
    platform, the throne (dark carved wood, blackened iron, restrained gold) on a low dais, and a tall
    burgundy imperial banner hanging in a recessed niche of the end wall
  * polished dark stone floor (slab joints, screen-space reflective sheen) with a porphyry and gold inlay
    runner down the aisle ending in a porphyry roundel under the steps (KNEEL_MARK)
  * a restrained mosaic band (burgundy + gold) above the arcade, gold necking on the capitals
  * painted animated fire (lib/fx_fire): sconce torches, candelabra, four braziers with coals and embers;
    flames live in THRONE_Atmos (no ink), their flickering lights in THRONE_Lights (old names kept)
  * two enormous bronze door leaves with iron strap hinges at the entrance, each parented to a hinge
    empty (Door_Hinge_L / Door_Hinge_R) so they can be animated
  * a hard, high daylight key (sun) through the east clerestory only: every window drops a pool of light
    on the aisle centre line (one on KNEEL_MARK, one on the throne); faked volumetric shafts (crossed
    transparent emissive cards computed from the sun direction, uneven density) and floating dust motes
  * guard marks GUARD_01..08 between the pillars, THRONE_SEAT, ADRIAN_MARK, KNEEL_MARK, DOOR_MARK
  * scale stand-ins (collection THRONE_Proxies, hide for final): a 2.13 m man kneeling at KNEEL_MARK,
    a 1.83 m man seated on the throne, a 1.78 m standing figure near the kneel mark, 8 guards
  * four cameras: CAM_Doors_24, CAM_Throne_35, CAM_Kneel_50, CAM_Side_85 (landscape 16:9)

World layout (metres): +Y = north (throne end), the entrance doors in the south wall at y = 0, x = 0 is
the centre line of the aisle, Z up, floor at z = 0.

Door animation: Door_Hinge_L.rotation_euler.z = +90 deg and Door_Hinge_R.rotation_euler.z = -90 deg open
both leaves fully into the hall (0 = closed). Each hinge carries the custom property "open_deg" (sign).

Collections: THRONE (all), THRONE_Architecture, THRONE_Atmos (shafts, dust, glass, outside light: no
ink lines), THRONE_Lights, THRONE_Cams, THRONE_Marks, THRONE_Proxies.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "lib"))

from look import toon, flat  # noqa: E402
import env_tools as et  # noqa: E402
from env_tools import Batch, srgb  # noqa: E402
import prop_tools as pt  # noqa: E402
import fx_fire  # noqa: E402

# ----------------------------------------------------------------------------- layout constants
X_IN = 9.0            # inner face of the outer (aisle) walls
X_OUT = 10.6          # outer face of the outer walls
COL_X = 5.0           # column / arcade wall centre line
NAVE_T = 1.2          # thickness of the arcade + clerestory wall
NAVE_IN = COL_X - NAVE_T / 2      # 4.4: inner face of the clerestory wall
Y_S = 0.0             # south inner wall face (doors)
Y_N = 60.0            # north inner wall face (throne wall)
COLS_Y = [6.0, 12.0, 18.0, 24.0, 30.0, 36.0, 42.0]
PIER_Y = 48.0         # great transverse arch on square piers, start of the throne bay
IMPOST = 9.6          # top of the column capitals (arcade springing)
ARC_R = 2.25          # arcade arch radius
FRIEZE_Z = (12.2, 12.8)
CORNICE_Z = 13.0
WIN_Z = (13.6, 17.6)  # clerestory window: sill .. springing of its round head
WIN_W = 1.3
VAULT_Z = 18.2        # vault springing
VAULT_R = NAVE_IN     # 4.4 -> crown 22.6
AISLE_CEIL = 11.6
STEP_N = 7
STEP_RISE = 0.2
STEP_RUN = 0.52
STEP_Y0 = 47.0                                   # foot of the first step (under the great arch)
PLAT_Z = STEP_N * STEP_RISE                      # 1.4
PLAT_Y0 = STEP_Y0 + STEP_N * STEP_RUN            # 53.24
STEP_W = 7.6
THRONE_Y = 57.4
DAIS_H = 0.25
DOOR_W = 5.8
DOOR_H = 9.4
KNEEL = (0.0, 45.5, 0.0)          # in the light pool of the last nave window

# sun: hard, high afternoon daylight from the east, travelling west (-x) and a little north (+y), steep
# enough that every clerestory shaft lands as a pool of light on the centre line of the aisle (the walk
# from the doors passes through light and shadow), one pool on KNEEL_MARK and one on the throne.
SUN_EL = 73.0
SUN_DIR = Vector((-1.0, 0.12, 0.0)).normalized() * math.cos(math.radians(SUN_EL)) + \
    Vector((0, 0, -math.sin(math.radians(SUN_EL))))

PAL = {
    "stone": "#77716A", "stone_sh": "#1A1B20",
    "trim": "#857E74", "col": "#6B655D", "vault": "#625E58",
    "floor": "#2A292B", "porphyry": "#5B1E26", "gold": "#8A6A36",
    "burgundy": "#4E1620", "wood": "#2B1E17", "iron": "#1B1C20", "bronze": "#43311F",
}


def _gloss(m, amt=0.35, rough=0.12, col=(0.9, 0.85, 0.78), mask=None):
    """Add a screen-space reflective sheen on top of a toon material (polished stone)."""
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = rough
    gl.inputs["Color"].default_value = (*col, 1)
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(gl.outputs[0], add.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    if mask is None:
        mix.inputs[0].default_value = amt
    else:
        nt.links.new(et._math(nt, "MULTIPLY", mask, amt), mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def soft_ramp(m, mid=0.5, mix=0.3):
    """Soften a toon material's light ramp above the shadow edge: base -> hi becomes one linear gradient
    (no flat plateau + hard step into the highlight), so a pool of practical light on polished stone falls
    off gently instead of printing a sharp-edged disc where it crosses the highlight threshold."""
    rp = next(n for n in m.node_tree.nodes if n.type == "VALTORGB" and len(n.color_ramp.elements) == 4)
    cr = rp.color_ramp
    el = sorted(cr.elements, key=lambda e: e.position)
    base, hi = tuple(el[1].color), tuple(el[3].color)
    cr.interpolation = "LINEAR"
    el[2].position = mid
    el[2].color = tuple(b + (h - b) * mix for b, h in zip(base, hi))
    el[3].position = 1.0
    return m


def wall_depth(m, z0, z1, top=0.55, mottle=0.18, warm=(1.0, 0.86, 0.7), cool=(0.72, 0.76, 0.86), scale=0.35):
    """Painted depth on big plain walls (world space): darker toward the top (z0 -> z1 fades to `top`),
    large soft mottled patches of warm / cool tint (old plaster, smoke, damp) so a wall never reads as one
    flat beige plane."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    g = et._maprange(nt, sp.outputs["Z"], z0, z1, 1.0, top)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    mt = et._maprange(nt, nz.outputs[0], 0.3, 0.7, 1.0 - mottle, 1.0 + mottle * 0.5)
    k = et._math(nt, "MULTIPLY", g, mt)
    cm = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(k, cm.inputs[i])
    out = et._mix(nt, "MULTIPLY", col, cm.outputs[0], 1.0)
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = scale * 0.6
    nz2.inputs["Detail"].default_value = 2.0
    nt.links.new(geo.outputs["Position"], nz2.inputs["Vector"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    nt.links.new(et._maprange(nt, nz2.outputs[0], 0.35, 0.65), tint.inputs["Factor"])
    tint.inputs["A"].default_value = (*cool, 1)
    tint.inputs["B"].default_value = (*warm, 1)
    out = et._mix(nt, "MULTIPLY", out, tint.outputs["Result"], 0.35)
    nt.links.new(out, em.inputs["Color"])
    return m


def stencil_lattice(m, z0, z1, ochre, red, cell=(1.1, 1.5)):
    """Painted wall decoration (world space, band z0..z1 on walls running along y): a faded ochre lozenge
    lattice with a small red quatrefoil dot in every cell, worn by noise -- the old painted plaster of the
    aisles between the tapestries."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    u = et._math(nt, "DIVIDE", sp.outputs["Y"], cell[0])
    v = et._math(nt, "DIVIDE", sp.outputs["Z"], cell[1])
    fu = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(nt, "FRACT", u), 0.5))
    fv = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(nt, "FRACT", v), 0.5))
    d = et._math(nt, "ADD", fu, fv)                       # diamond distance, 0.5 on the lattice lines
    line = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", d, 0.455), et._math(nt, "LESS_THAN", d, 0.53))
    dot = et._math(nt, "LESS_THAN", d, 0.07)
    band = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", sp.outputs["Z"], z0),
                    et._math(nt, "LESS_THAN", sp.outputs["Z"], z1))
    wear = nt.nodes.new("ShaderNodeTexNoise")
    wear.inputs["Scale"].default_value = 3.0
    wear.inputs["Detail"].default_value = 4.0
    nt.links.new(geo.outputs["Position"], wear.inputs["Vector"])
    wf = et._maprange(nt, wear.outputs[0], 0.35, 0.6, 0.0, 0.85)
    a1 = et._math(nt, "MULTIPLY", et._math(nt, "MULTIPLY", line, band), wf)
    a2 = et._math(nt, "MULTIPLY", et._math(nt, "MULTIPLY", dot, band), wf)
    out = et._mix(nt, "MULTIPLY", col, ochre, a1)
    out = et._mix(nt, "MULTIPLY", out, red, a2)
    nt.links.new(out, em.inputs["Color"])
    return m


def marble_veins(m, dark=(0.55, 0.5, 0.5), scale=1.4):
    """Book-matched looking veining for revetment panels (world space wave + noise, soft dark veins)."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 9.0
    wv.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], wv.inputs["Vector"])
    vein = et._maprange(nt, wv.outputs["Fac"], 0.0, 0.12, 1.0, 0.0)
    out = et._mix(nt, "MULTIPLY", col, dark, vein)
    nt.links.new(out, em.inputs["Color"])
    return m


def floor_slabs(m, size=(1.8, 1.2), joint=0.006, var=0.16):
    """Large polished slabs: world-XY brick pattern with fine pale joints, faint cloudy veining."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size[0]
    br.inputs["Row Height"].default_value = size[1]
    br.inputs["Mortar Size"].default_value = joint
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (1 - var, 1 - var, 1 - var * 0.8, 1)
    br.inputs["Mortar"].default_value = (1.7, 1.65, 1.6, 1)
    nt.links.new(geo.outputs["Position"], br.inputs["Vector"])
    out = et._mix(nt, "MULTIPLY", col, br.outputs["Color"], 1.0)
    nt.links.new(out, em.inputs["Color"])
    return m


def mosaic_band(m, z0, z1, gold, ground):
    """Restrained mosaic frieze (world space, band between z0..z1): burgundy ground, thin gold border
    lines and a row of gold lozenges, read along whichever horizontal axis the face runs."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nt.links.new(geo.outputs["Normal"], sn.inputs[0])
    wx = et._math(nt, "GREATER_THAN", et._math(nt, "ABSOLUTE", sn.outputs["Y"]),
                  et._math(nt, "ABSOLUTE", sn.outputs["X"]))
    u = et._mix_val(nt, wx, sp.outputs["Y"], sp.outputs["X"])
    v = et._maprange(nt, sp.outputs["Z"], z0, z1, 0.0, 1.0)
    dv = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", v, 0.5))
    lines = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", dv, 0.36), et._math(nt, "LESS_THAN", dv, 0.43))
    fu = et._math(nt, "FRACT", et._math(nt, "MULTIPLY", u, 1 / 0.9))
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", fu, 0.5))
    lz = et._math(nt, "ADD", et._math(nt, "MULTIPLY", du, 1.1), dv)
    loz = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", lz, 0.27), et._math(nt, "GREATER_THAN", lz, 0.17))
    dot = et._math(nt, "LESS_THAN", lz, 0.07)
    mask = et._math(nt, "MAXIMUM", lines, et._math(nt, "MAXIMUM", loz, dot))
    base = et._mix(nt, "MULTIPLY", col, ground, 1.0)
    out = et._mix(nt, "MULTIPLY", col, gold, 1.0)
    res = nt.nodes.new("ShaderNodeMix")
    res.data_type = "RGBA"
    nt.links.new(mask, res.inputs["Factor"])
    nt.links.new(base, res.inputs["A"])
    nt.links.new(out, res.inputs["B"])
    # tesserae: tiny cell breakup
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 28.0
    nt.links.new(geo.outputs["Position"], vo.inputs["Vector"])
    tes = et._maprange(nt, vo.outputs["Distance"], 0.0, 0.6, 0.78, 1.08)
    fin = et._mix(nt, "MULTIPLY", res.outputs["Result"], (1, 1, 1), 1.0)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(fin, mul.inputs["A"])
    cm = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(tes, cm.inputs[i])
    nt.links.new(cm.outputs[0], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], em.inputs["Color"])
    return m


def emblem_mask(nt, border=0.07):
    """Original imperial device for the banner (UV space): a gold double border, a ring around a solid
    disc with a vertical blade through it, and a fringe band at the foot."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", u, 0.5))
    bord = et._math(nt, "GREATER_THAN", du, 0.5 - border * 0.55)
    bord2 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", du, 0.5 - border * 1.5),
                     et._math(nt, "LESS_THAN", du, 0.5 - border * 1.15))
    mask = et._math(nt, "MAXIMUM", bord, bord2)
    # device centred at v = 0.66 (the banner is ~4.5x taller than wide: scale v to keep it round)
    asp = 4.4
    dvv = et._math(nt, "MULTIPLY", et._math(nt, "SUBTRACT", v, 0.68), asp)
    r = et._math(nt, "SQRT", et._math(nt, "ADD", et._math(nt, "MULTIPLY", du, du), et._math(nt, "MULTIPLY", dvv, dvv)))
    ring = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", r, 0.3), et._math(nt, "GREATER_THAN", r, 0.25))
    disc = et._math(nt, "LESS_THAN", r, 0.12)
    adv = et._math(nt, "ABSOLUTE", dvv)
    blade = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", du, 0.025),
                     et._math(nt, "LESS_THAN", adv, et._math(nt, "SUBTRACT", 0.55, et._math(nt, "MULTIPLY", du, 6.0))))
    dev = et._math(nt, "MAXIMUM", ring, et._math(nt, "MAXIMUM", disc, blade))
    mask = et._math(nt, "MAXIMUM", mask, dev)
    bottom = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", v, 0.085), et._math(nt, "GREATER_THAN", v, 0.065))
    top = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", v, 0.975), et._math(nt, "GREATER_THAN", v, 0.96))
    return et._math(nt, "MAXIMUM", mask, et._math(nt, "MAXIMUM", bottom, top))


def border_mask(nt, border=0.06):
    """Tapestry device (UV space): gold double border, a lozenge at the centre and a fringe band."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", u, 0.5))
    dv = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", v, 0.55))
    b1 = et._math(nt, "GREATER_THAN", du, 0.5 - border)
    b2 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", du, 0.5 - border * 2.2),
                  et._math(nt, "LESS_THAN", du, 0.5 - border * 1.7))
    lz = et._math(nt, "ADD", du, et._math(nt, "MULTIPLY", dv, 0.55))
    loz = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", lz, 0.2), et._math(nt, "GREATER_THAN", lz, 0.16))
    dot = et._math(nt, "LESS_THAN", lz, 0.07)
    foot = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", v, 0.12), et._math(nt, "GREATER_THAN", v, 0.09))
    top = et._math(nt, "GREATER_THAN", v, 0.95)
    m = et._math(nt, "MAXIMUM", b1, b2)
    m = et._math(nt, "MAXIMUM", m, et._math(nt, "MAXIMUM", loz, dot))
    return et._math(nt, "MAXIMUM", m, et._math(nt, "MAXIMUM", foot, top))


def runner_pattern(m, x_half, gold, porph, dark):
    """Opus-sectile runner inlaid in the aisle (world space, strip |x| < x_half): a pale marble ground,
    gold edge fillets, dark serpentine border bands, and a chain of porphyry roundels ringed in gold
    alternating with dark lozenges every 3 m. Reads as a bright leading line on the dark floor."""
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    ax = et._math(nt, "ABSOLUTE", sp.outputs["X"])
    y = sp.outputs["Y"]
    # border bands across x
    edge_g = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", ax, x_half - 0.07),
                      et._math(nt, "LESS_THAN", ax, x_half - 0.02))
    band = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", ax, x_half - 0.42),
                    et._math(nt, "LESS_THAN", ax, x_half - 0.1))
    inner_g = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", ax, x_half - 0.48),
                       et._math(nt, "LESS_THAN", ax, x_half - 0.44))
    # band: small gold squares every 0.5 m set diagonally in the dark band
    fb = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(nt, "FRACT", et._math(nt, "MULTIPLY", y, 2.0)), 0.5))
    cb = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", ax, x_half - 0.26))
    bsq = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", et._math(nt, "ADD", et._math(nt, "MULTIPLY", fb, 0.5), cb), 0.09), band)
    # centre field: roundels every 3 m (porphyry disc, gold ring), dark lozenges between
    fy = et._math(nt, "SUBTRACT", et._math(nt, "FRACT", et._math(nt, "DIVIDE", y, 3.0)), 0.5)
    dy = et._math(nt, "MULTIPLY", fy, 3.0)
    r = et._math(nt, "SQRT", et._math(nt, "ADD", et._math(nt, "MULTIPLY", dy, dy), et._math(nt, "MULTIPLY", ax, ax)))
    disc = et._math(nt, "LESS_THAN", r, 0.5)
    ring = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", r, 0.62), et._math(nt, "GREATER_THAN", r, 0.54))
    ring2 = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", r, 0.3), et._math(nt, "GREATER_THAN", r, 0.26))
    fy2 = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(nt, "FRACT", et._math(nt, "DIVIDE", y, 3.0)), 0.0))
    dy2 = et._math(nt, "MULTIPLY", et._math(nt, "MINIMUM", fy2, et._math(nt, "SUBTRACT", 1.0, fy2)), 3.0)
    lz = et._math(nt, "ADD", et._math(nt, "MULTIPLY", dy2, 0.75), ax)
    loz = et._math(nt, "LESS_THAN", lz, 0.42)
    lozg = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", lz, 0.5), et._math(nt, "GREATER_THAN", lz, 0.44))
    gm = et._math(nt, "MAXIMUM", et._math(nt, "MAXIMUM", edge_g, inner_g), et._math(nt, "MAXIMUM", ring, bsq))
    gm = et._math(nt, "MAXIMUM", gm, et._math(nt, "MAXIMUM", lozg, ring2))
    pm = et._math(nt, "MULTIPLY", disc, et._math(nt, "SUBTRACT", 1.0, ring2))
    dm = et._math(nt, "MAXIMUM", et._math(nt, "MULTIPLY", band, et._math(nt, "SUBTRACT", 1.0, bsq)),
                  et._math(nt, "MULTIPLY", loz, et._math(nt, "SUBTRACT", 1.0, gm)))

    def layer(a, mask, tint):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(mask, mx.inputs["Factor"])
        nt.links.new(a, mx.inputs["A"])
        nt.links.new(et._mix(nt, "MULTIPLY", col, tint, 1.0), mx.inputs["B"])
        return mx.outputs["Result"]

    out = layer(col, dm, dark)
    out = layer(out, pm, porph)
    out = layer(out, gm, gold)
    nt.links.new(out, em.inputs["Color"])
    return m


def gold_trim(m, mask_fn, gold, base):
    """Paint gold where mask_fn is 1 on a toon material: the shaded luminance (relative to the base
    colour's) scales a gold colour, so the trim follows the painted light without the hue drift of a
    per-channel multiply."""
    nt, em, col = et._emission_input(m)
    mask = mask_fn(nt)
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(col, bw.inputs[0])
    lb = 0.2126 * base[0] + 0.7152 * base[1] + 0.0722 * base[2]
    k = et._math(nt, "MULTIPLY", bw.outputs[0], 1.0 / max(lb, 1e-3))
    k = et._math(nt, "MINIMUM", et._math(nt, "POWER", k, 0.8), 3.0)
    cm = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(et._math(nt, "MULTIPLY", k, gold[i]), cm.inputs[i])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(mask, mx.inputs["Factor"])
    nt.links.new(col, mx.inputs["A"])
    nt.links.new(cm.outputs[0], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], em.inputs["Color"])
    return m


def shaft_mat(name, color, alpha):
    """Fake volumetric light: transparent warm emission, soft at the edges of each face, densest near
    the window, fading out just above the floor; broken by slow streaky noise (dust in the air)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", u, 0.5))
    edge = et._math(nt, "POWER", et._maprange(nt, du, 0.5, 0.04, 0.0, 1.0), 2.2)
    along = et._maprange(nt, v, 0.0, 1.0, 1.0, 0.15)
    foot = et._maprange(nt, v, 1.0, 0.7, 0.0, 1.0)
    head = et._maprange(nt, v, 0.0, 0.04, 0.0, 1.0)
    a = et._math(nt, "MULTIPLY", et._math(nt, "MULTIPLY", edge, along), et._math(nt, "MULTIPLY", foot, head))
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.0
    nz.inputs["Detail"].default_value = 2.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 0.6, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    a = et._math(nt, "MULTIPLY", a, et._maprange(nt, nz.outputs["Fac"], 0.3, 0.7, 0.55, 1.2))
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "amt"
    a = et._math(nt, "MULTIPLY", a, at.outputs["Fac"])
    a = et._math(nt, "MINIMUM", et._math(nt, "MULTIPLY", a, alpha), 1.0)
    nt.links.new(a, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    et._blended(m)
    return m


def _mats():
    M = {}
    sh = srgb(PAL["stone_sh"])
    rim_cool = (0.75, 0.78, 0.85)
    M["stone"] = wall_depth(et.masonry(toon("TR_Stone_Wall", srgb(PAL["stone"]), sh, hi=srgb("#BFAF96"), rim=rim_cool,
                                            rim_amt=0.08, paint=0.2),
                                       brick_w=1.25, row_h=0.56, mortar=0.010, mortar_col=(0.45, 0.44, 0.45), var=0.14,
                                       damp_h=0.01, bump=0.2, streaks=False), 3.0, VAULT_Z + 4, top=0.8, mottle=0.12)
    # throne-bay walls: same ashlar, but painted depth (dark toward the vault, smoky mottling) so the
    # big plain faces around the platform never read flat
    M["stone_bay"] = wall_depth(et.masonry(toon("TR_Stone_Bay", srgb("#6A645D"), sh, hi=srgb("#A99A84"), rim=rim_cool,
                                                rim_amt=0.06, paint=0.3),
                                           brick_w=1.25, row_h=0.56, mortar=0.010, mortar_col=(0.42, 0.41, 0.42),
                                           var=0.2, damp_h=0.01, bump=0.25, streaks=True),
                                PLAT_Z + 1.0, VAULT_Z, top=0.45, mottle=0.28)
    # aisle outer walls: worn painted lozenge lattice between dado and tapestry rods + mottled depth
    M["stone_aisle"] = wall_depth(stencil_lattice(
        et.masonry(toon("TR_Stone_Aisle", srgb("#6F695F"), sh, hi=srgb("#B3A38C"), rim=rim_cool, rim_amt=0.06,
                        paint=0.25),
                   brick_w=1.25, row_h=0.56, mortar=0.010, mortar_col=(0.45, 0.44, 0.45), var=0.16,
                   damp_h=0.01, bump=0.2, streaks=False),
        3.3, 8.9, ochre=(1.15, 0.85, 0.5), red=(0.75, 0.3, 0.28)), 2.0, AISLE_CEIL, top=0.6, mottle=0.22)
    M["revet"] = _gloss(marble_veins(toon("TR_Revetment_Marble", srgb("#4C2E2C"), srgb("#120A0B"), hi=srgb("#A07D6A"),
                                          rim_amt=0.05, paint=0.2), dark=(0.45, 0.38, 0.38)), amt=0.14, rough=0.12)
    M["revet_green"] = _gloss(marble_veins(toon("TR_Revetment_Verde", srgb("#2C3A33"), srgb("#0A0F0D"),
                                                hi=srgb("#7F9784"), rim_amt=0.05, paint=0.2),
                                           dark=(0.5, 0.55, 0.52), scale=1.9), amt=0.14, rough=0.12)
    M["vault"] = et.masonry(toon("TR_Stone_Vault", srgb(PAL["vault"]), sh, rim=rim_cool, rim_amt=0.05, paint=0.25),
                            brick_w=1.1, row_h=0.5, mortar=0.010, mortar_col=(0.45, 0.44, 0.45), var=0.12,
                            damp_h=0.01, bump=0.15, streaks=False)
    M["trim"] = et.masonry(toon("TR_Stone_Trim", srgb(PAL["trim"]), sh, hi=srgb("#C2B198"), rim=rim_cool, rim_amt=0.1, paint=0.2),
                           brick_w=1.6, row_h=0.9, mortar=0.006, mortar_col=(0.5, 0.5, 0.5), var=0.08,
                           damp_h=0.01, bump=0.1, streaks=False)
    M["column"] = _gloss(toon("TR_Column_Marble", srgb(PAL["col"]), srgb("#16161A"), hi=srgb("#CDBDA3"), rim=rim_cool, rim_amt=0.15,
                              paint=0.25), amt=0.06, rough=0.3)
    M["floor"] = _gloss(floor_slabs(toon("TR_Floor_Polished", srgb(PAL["floor"]), srgb("#09090B"), hi=srgb("#A88C68"),
                                         rim_amt=0.0, paint=0.15, brush=0.3)), amt=0.42, rough=0.06)
    M["steps"] = _gloss(floor_slabs(toon("TR_Steps_Polished", srgb("#4A4541"), srgb("#0E0E11"), hi=srgb("#A88C68"),
                                         rim_amt=0.05, paint=0.15, brush=0.3), size=(2.4, 0.52)), amt=0.2, rough=0.1)
    soft_ramp(M["steps"])
    M["porphyry"] = _gloss(toon("TR_Porphyry", srgb(PAL["porphyry"]), srgb("#1A070A"), rim_amt=0.0, paint=0.3),
                           amt=0.4, rough=0.06)
    gold = toon("TR_Gold", srgb(PAL["gold"]), (0.05, 0.03, 0.015), hi=(0.85, 0.66, 0.32), rim=(1.0, 0.82, 0.5),
                rim_amt=0.35, paint=0.12)
    M["gold"] = pt.add_spec(gold, color=(1.0, 0.86, 0.55), rough=0.2, lo=0.2, hi=0.35)
    M["gold_matte"] = toon("TR_Gold_Matte", srgb("#6E5028"), (0.05, 0.03, 0.015), hi=(0.48, 0.33, 0.15),
                           rim=(1.0, 0.8, 0.5), rim_amt=0.15, paint=0.15)
    M["gold_inlay"] = _gloss(toon("TR_Gold_Inlay", srgb(PAL["gold"]), (0.06, 0.04, 0.02), rim_amt=0.0, paint=0.1),
                             amt=0.35, rough=0.08, col=(1.0, 0.85, 0.55))
    M["mosaic"] = mosaic_band(toon("TR_Mosaic", (0.9, 0.9, 0.9), (0.06, 0.05, 0.05), rim_amt=0.0, paint=0.1),
                              FRIEZE_Z[0], FRIEZE_Z[1], gold=tuple(c / 0.9 for c in srgb(PAL["gold"])),
                              ground=tuple(c / 0.9 for c in srgb(PAL["burgundy"])))
    M["wood"] = pt.add_grain(toon("TR_Throne_Wood", srgb(PAL["wood"]), (0.012, 0.008, 0.008), hi=(0.32, 0.22, 0.16),
                                  rim=(0.9, 0.7, 0.5), rim_amt=0.2, paint=0.25), scale=6.0, dark=0.7)
    M["iron"] = pt.add_spec(toon("TR_Iron_Black", srgb(PAL["iron"]), (0.006, 0.006, 0.008), hi=(0.3, 0.32, 0.36),
                                 rim=(0.8, 0.85, 1.0), rim_amt=0.3, paint=0.12), rough=0.3, lo=0.25, hi=0.4,
                            color=(0.7, 0.72, 0.78))
    M["bronze"] = pt.add_spec(toon("TR_Bronze_Door", srgb(PAL["bronze"]), (0.03, 0.02, 0.012), hi=(0.5, 0.36, 0.2),
                                   rim=(1.0, 0.78, 0.5), rim_amt=0.3, paint=0.25), rough=0.3, lo=0.22, hi=0.38,
                              color=(0.95, 0.75, 0.45), amount=0.6)
    bur = srgb(PAL["burgundy"])
    # the banner is the focal point: a richer, lighter crimson-burgundy than the guards' cloth, a brighter
    # gold, and a touch of self-illumination (emit) so it holds in shadow without flooding the walls
    bb = srgb("#7A1C2A")
    red = toon("TR_Banner_Burgundy", bb, (0.05, 0.008, 0.016), hi=(0.62, 0.14, 0.15), rim=(1.0, 0.55, 0.4),
               rim_amt=0.25, paint=0.3, emit=1.35)
    M["banner"] = gold_trim(red, lambda nt: emblem_mask(nt), srgb("#C29A4E"), bb)
    tap = srgb("#2C0D13")
    tp = toon("TR_Tapestry", tap, (0.02, 0.005, 0.008), hi=(0.3, 0.08, 0.09), rim=(1.0, 0.55, 0.4), rim_amt=0.15,
              paint=0.3)
    M["tapestry"] = gold_trim(tp, lambda nt: border_mask(nt), srgb("#6E5530"), tap)
    rn = toon("TR_Runner_Marble", srgb("#958A78"), srgb("#1E1C1E"), hi=srgb("#D7B98C"), rim_amt=0.0, paint=0.3,
              brush=0.34)
    M["runner"] = _gloss(runner_pattern(rn, 1.5, gold=tuple(c / 0.3 for c in srgb("#B08A45")),
                                        porph=tuple(c / 0.3 for c in srgb("#6A1F27")),
                                        dark=tuple(c / 0.3 for c in srgb("#1D2224"))), amt=0.3, rough=0.08)
    M["dado"] = _gloss(toon("TR_Dado_Marble", srgb("#3A3536"), srgb("#0E0D10"), hi=srgb("#9E8E7A"),
                            rim_amt=0.05, paint=0.25), amt=0.12, rough=0.15)
    M["wax"] = toon("TR_Candle_Wax", srgb("#D9CCB2"), srgb("#4A3B2E"), hi=srgb("#F2E6CC"), rim_amt=0.2, paint=0.15)
    M["mosaic_aisle"] = mosaic_band(toon("TR_Mosaic_Aisle", (0.9, 0.9, 0.9), (0.06, 0.05, 0.05), rim_amt=0.0, paint=0.1),
                                    9.4, 10.1, gold=tuple(c / 0.9 for c in srgb(PAL["gold"])),
                                    ground=tuple(c / 0.9 for c in srgb(PAL["burgundy"])))
    M["cushion"] = toon("TR_Cushion_Burgundy", bur, (0.03, 0.006, 0.012), rim_amt=0.15, paint=0.3)
    M["glass"] = flat("TR_Window_Light", (1.0, 0.93, 0.80), 4.0)
    M["glass_cool"] = flat("TR_Window_Shade", (0.62, 0.68, 0.78), 1.6)
    M["outside"] = flat("TR_Outside_Day", (1.0, 0.92, 0.78), 3.0)
    M["shaft"] = shaft_mat("TR_Light_Shaft", (0.85, 0.7, 0.5), 0.2)
    M["dust"] = flat("TR_Dust", (1.0, 0.9, 0.72), 1.3)
    M["proxy"] = toon("TR_Proxy_Standin", srgb("#5E6B78"), (0.05, 0.06, 0.08), rim=(0.9, 0.9, 1.0), rim_amt=0.3,
                      paint=0.1)
    M["proxy_hero"] = toon("TR_Proxy_Aldric", srgb("#3A3E46"), (0.02, 0.02, 0.03), rim=(0.9, 0.9, 1.0), rim_amt=0.4,
                           paint=0.1)
    M["guard_cloak"] = toon("TR_Guard_Cloak", bur, (0.025, 0.006, 0.01), rim_amt=0.2, paint=0.3)
    M["guard_steel"] = pt.add_spec(toon("TR_Guard_Steel", srgb("#2A2C31"), (0.008, 0.008, 0.01),
                                        hi=(0.4, 0.42, 0.46), rim=(0.85, 0.9, 1.0), rim_amt=0.35, paint=0.1),
                                   rough=0.25, lo=0.25, hi=0.4)
    return M


# ----------------------------------------------------------------------------- modular pieces
def arch_ring(b, axis, c, r, thick, depth, z_spring, seg=13, extra=0.0):
    """Semicircular ring of voussoirs. axis='y': arch spans along y in the plane x = c[0] (arcade);
    axis='x': spans along x in the plane y = c[1]. depth = wall thickness of the soffit."""
    for i in range(seg):
        a = math.pi * (i + 0.5) / seg
        rm = r + thick / 2
        u = -rm * math.cos(a)
        z = z_spring + rm * math.sin(a)
        ang = math.degrees(a) - 90
        L = math.pi * rm / seg * 0.97
        if axis == "y":
            b.box((c[0], c[1] + u, z), (depth + extra, L, thick), rot=(ang, 0, 0), bevel=0.02)
        else:
            b.box((c[0] + u, c[1], z), (L, depth + extra, thick), rot=(0, -ang, 0), bevel=0.02)


def sweep_ring(b, axis, c, r_in, thick, depth, z_spring, seg=32):
    """One continuous semicircular rib (no voussoir joints -> clean ink): rectangular section
    thick (radial) x depth, in the plane x = c[0] (axis 'y') or y = c[1] (axis 'x')."""
    bm = b.bm
    rings = []
    for i in range(seg + 1):
        a = math.pi * i / seg
        ring = []
        for rr in (r_in, r_in + thick):
            for d in (-depth / 2, depth / 2):
                u = -rr * math.cos(a)
                z = z_spring + rr * math.sin(a)
                p = (c[0] + d, c[1] + u, z) if axis == "y" else (c[0] + u, c[1] + d, z)
                ring.append(bm.verts.new(p))
        rings.append(ring)              # order: in-front, in-back, out-front, out-back
    quads = ((0, 1), (1, 3), (3, 2), (2, 0))
    for i in range(seg):
        A, B = rings[i], rings[i + 1]
        for p, q in quads:
            bm.faces.new((A[p], A[q], B[q], B[p]))
    for R in (rings[0], rings[-1]):
        bm.faces.new((R[0], R[1], R[3], R[2]))


def spandrels(b, axis, c, r, z_spring, z_top, depth, n=10):
    """Fill the wall between a round arch (radius r, centre c, springing z_spring) and z_top."""
    for s in (-1, 1):
        for k in range(n):
            # slice k covers u in [r*cos(a_hi), r*cos(a_lo)] from the centre line
            a_lo = math.pi / 2 * k / n
            a_hi = math.pi / 2 * (k + 1) / n
            u0, u1 = r * math.cos(a_hi), r * math.cos(a_lo)
            zz = z_spring + r * math.sin(a_hi)          # arch top under this slice (conservative)
            mid = s * (u0 + u1) / 2
            w = (u1 - u0) + 0.02
            hh = z_top - zz + 0.05
            if hh <= 0:
                continue
            if axis == "y":
                b.box((c[0], c[1] + mid, zz + hh / 2 - 0.05), (depth, w, hh))
            else:
                b.box((c[0] + mid, c[1], zz + hh / 2 - 0.05), (w, depth, hh))


def window_opening(b_stone, b_trim, b_glass, x_face, xc, y, z0, z1, w, thick, outward, glass_mat_key):
    """Tall narrow round-headed window through a wall that runs along y (wall centre xc).
    The wall itself is built by the caller around a rectangular hole (y-w/2..y+w/2, z0..z1+w/2);
    here: the round head fill (two quarter infill stacks), a splayed sill and the glazing card."""
    r = w / 2
    # infill the corners of the rectangular hole above the springing, leaving a round head
    n = 6
    for s in (-1, 1):
        for k in range(n):
            a_lo = math.pi / 2 * k / n
            a_hi = math.pi / 2 * (k + 1) / n
            u0, u1 = r * math.cos(a_hi), r * math.cos(a_lo)
            zz = z1 + r * math.sin(a_hi)
            hh = (z1 + r) - zz + 0.02
            if hh > 0.01:
                b_stone.box((xc, y + s * (u0 + u1) / 2, zz + hh / 2), (thick, u1 - u0 + 0.01, hh))
    # sloped sill
    b_trim.box((xc, y, z0 - 0.06), (thick + 0.04, w + 0.3, 0.12), bevel=0.02)
    # glazing card set deep in the wall (seen as the bright sky / leaded light)
    b_glass.box((xc + outward * (thick / 2 - 0.12), y, (z0 + z1 + r) / 2), (0.02, w, z1 + r - z0))


def build_architecture(C, Ca, M):
    st, trim, vault, col, gold, mos, dark = (Batch() for _ in range(7))
    glass_e, glass_w = Batch(), Batch()
    aw, bw = Batch(), Batch()          # aisle outer walls (painted lattice), throne-bay walls (painted depth)
    wins = []          # (y, z0, z1, w) of east windows that let the sun in (for the shafts)

    # ---------------------------------------------------------------- outer shell
    L = Y_N - Y_S
    for s in (-1, 1):
        # aisle outer walls
        aw.box((s * (X_IN + X_OUT) / 2, (Y_S + PIER_Y) / 2, AISLE_CEIL / 2 + 0.5), (X_OUT - X_IN, PIER_Y - Y_S + 3.0,
                                                                                    AISLE_CEIL + 1.0))
        # aisle ceiling / roof slab
        vault.box((s * (COL_X + X_OUT) / 2, (Y_S + PIER_Y) / 2, AISLE_CEIL + 0.35), (X_OUT - COL_X, PIER_Y - Y_S + 2.0,
                                                                                      0.7))
        # aisle end walls at the throne bay (y = PIER_Y .. PIER_Y + 1)
        st.box((s * (COL_X + X_IN) / 2, PIER_Y + 0.6, AISLE_CEIL / 2), (X_IN - COL_X + 0.4, 1.2, AISLE_CEIL + 0.2))
    # south wall (doors) with the great doorway: lintel + relieving arch, rest solid
    sw_t = 2.0
    zt = VAULT_Z + VAULT_R + 1.0
    for s in (-1, 1):
        w = X_OUT - DOOR_W / 2
        st.box((s * (DOOR_W / 2 + w / 2), Y_S - sw_t / 2, zt / 2), (w, sw_t, zt))
    st.box((0, Y_S - sw_t / 2, (DOOR_H + zt) / 2), (DOOR_W + 0.2, sw_t, zt - DOOR_H))
    # door frame: jamb blocks and a monolithic lintel, a relieving arch above with a blind tympanum
    for s in (-1, 1):
        z = 0.0
        k = 0
        while z < DOOR_H - 0.05:
            bh = min(1.1, DOOR_H - z)
            wj = 0.75 if k % 2 == 0 else 0.55
            trim.box((s * (DOOR_W / 2 + wj / 2 - 0.05), Y_S + 0.12, z + bh / 2), (wj, 0.45, bh * 0.97), bevel=0.03)
            z += bh
            k += 1
    trim.box((0, Y_S + 0.15, DOOR_H + 0.55), (DOOR_W + 1.8, 0.5, 1.1), bevel=0.04)
    trim.box((0, Y_S + 0.3, DOOR_H + 1.18), (DOOR_W + 2.3, 0.6, 0.2), bevel=0.03)
    arch_ring(trim, "x", (0, Y_S + 0.1), DOOR_W / 2 + 0.2, 0.7, 0.4, DOOR_H + 1.3, seg=15)
    mos.box((0, Y_S + 0.02, DOOR_H + 2.2), (DOOR_W - 0.6, 0.05, 1.2))
    # north wall: solid, with a tall recessed niche for the banner (round head) + gold edge
    nw_t = 2.4
    NW, NZ = 5.4, 17.0
    for s in (-1, 1):
        w = X_OUT - NW / 2
        bw.box((s * (NW / 2 + w / 2), Y_N + nw_t / 2, zt / 2), (w, nw_t, zt))
    bw.box((0, Y_N + nw_t / 2 + 0.9, zt / 2), (NW + 0.2, nw_t - 1.8, zt))     # niche back
    bw.box((0, Y_N + nw_t / 2, (NZ + NW / 2 + zt) / 2), (NW + 0.2, nw_t, zt - NZ - NW / 2))
    spandrels(bw, "x", (0, Y_N + 0.45), NW / 2, NZ, NZ + NW / 2 + 0.05, 0.9, n=8)
    arch_ring(trim, "x", (0, Y_N - 0.05), NW / 2 + 0.25, 0.5, 0.3, NZ, seg=15)
    for s in (-1, 1):
        trim.box((s * (NW / 2 + 0.25), Y_N - 0.05, (PLAT_Z + NZ) / 2), (0.5, 0.3, NZ - PLAT_Z))
        gold.box((s * (NW / 2 + 0.02), Y_N - 0.12, (PLAT_Z + NZ) / 2), (0.06, 0.06, NZ - PLAT_Z))

    # ---------------------------------------------------------------- nave walls: columns, arcade, clerestory
    cols_all = [Y_S] + COLS_Y + [PIER_Y]          # arcade bays between these stations
    for s in (-1, 1):
        x = s * COL_X
        # columns
        for y in COLS_Y:
            trim.box((x, y, 0.22), (1.75, 1.75, 0.44), bevel=0.04)                 # plinth
            col.cyl((x, y, 0.6), 0.78, 0.32, seg=24)                               # torus-ish base
            col.cyl((x, y, 0.82), 0.7, 0.14, seg=24)
            col.cyl((x, y, 0.89 + 3.95), 0.64, 7.9, r2=0.58, seg=24)                # shaft (slight taper)
            gold.cyl((x, y, 8.86), 0.62, 0.14, seg=24)                             # gold necking ring
            # impost (basket) capital: round -> square, then the dosseret block
            trim.cyl((x, y, 9.15), 0.62, 0.45, r2=1.0, seg=4, rot=(0, 0, 45))
            trim.box((x, y, IMPOST - 0.12), (1.55, 1.55, 0.24), bevel=0.03)
        # responds against the south wall and the great piers at PIER_Y
        trim.box((x, Y_S + 0.4, IMPOST / 2), (1.3, 0.8, IMPOST))
        st.box((x, PIER_Y + 0.4, (VAULT_Z + 1) / 2), (2.2, 2.6, VAULT_Z + 1))      # great pier
        trim.box((x, PIER_Y + 0.4, 0.3), (2.5, 2.9, 0.6), bevel=0.04)
        trim.box((x, PIER_Y + 0.4, VAULT_Z - 0.2), (2.5, 2.9, 0.4), bevel=0.04)
        # arcade arches + spandrels for every bay
        for y0, y1 in zip(cols_all[:-1], cols_all[1:]):
            yc = (y0 + y1) / 2
            half = (y1 - y0) / 2
            r = min(ARC_R, half - 0.75)
            arch_ring(trim, "y", (x, yc), r, 0.55, NAVE_T + 0.06, IMPOST, seg=13)
            spandrels(st, "y", (x, yc), r + 0.55, IMPOST, FRIEZE_Z[0], NAVE_T, n=9)
            # piers of wall between arches above the capitals
            for sgn in (-1, 1):
                yb = yc + sgn * (r + 0.55)
                ye = yc + sgn * half
                if abs(ye - yb) > 0.01:
                    st.box((x, (yb + ye) / 2, (IMPOST + FRIEZE_Z[0]) / 2), (NAVE_T, abs(ye - yb) + 0.02,
                                                                          FRIEZE_Z[0] - IMPOST))
        # frieze + cornice along the full nave wall (inner face); shallow projections so the steep sun
        # from the clerestory clears them
        ys0, ys1 = Y_S, PIER_Y
        mos.box((s * (NAVE_IN - 0.02), (ys0 + ys1) / 2, sum(FRIEZE_Z) / 2), (0.08, ys1 - ys0, FRIEZE_Z[1] - FRIEZE_Z[0]))
        st.box((x, (ys0 + ys1) / 2, sum(FRIEZE_Z) / 2), (NAVE_T, ys1 - ys0, FRIEZE_Z[1] - FRIEZE_Z[0]))
        trim.box((s * (NAVE_IN - 0.04), (Y_S + Y_N) / 2, FRIEZE_Z[1] + 0.08), (0.16, Y_N - Y_S, 0.16), bevel=0.02)
        trim.box((s * (NAVE_IN - 0.07), (Y_S + Y_N) / 2, CORNICE_Z), (0.26, Y_N - Y_S, 0.28), bevel=0.04)
        trim.box((s * (NAVE_IN - 0.06), (Y_S + Y_N) / 2, FRIEZE_Z[0] - 0.08), (0.2, Y_N - Y_S, 0.16), bevel=0.02)
        trim.box((s * (NAVE_IN - 0.06), (Y_S + Y_N) / 2, VAULT_Z - 0.1), (0.2, Y_N - Y_S, 0.22), bevel=0.03)
        # throne bay side walls below the clerestory (solid, full arcade thickness)
        bay0 = PIER_Y + 1.7
        bw.box((x, (bay0 + Y_N) / 2, FRIEZE_Z[1] / 2), (NAVE_T, Y_N - bay0, FRIEZE_Z[1]))
        # clerestory: a thinner wall flush with the nave face (0.6 m), one tall window per nave bay plus
        # two in the throne bay, the second placed so that its pool of sun lands on the throne seat
        z_lo, z_hi = FRIEZE_Z[1], VAULT_Z + 0.6
        wz0, wz1 = WIN_Z
        hw = WIN_W / 2
        ct = 0.6
        cx = s * (NAVE_IN + ct / 2)
        zc = (wz0 + wz1 + hw * 0.7) / 2
        off = (zc - (PLAT_Z + 1.2)) * (SUN_DIR.y / -SUN_DIR.z)
        bays = list(zip(cols_all[:-1], cols_all[1:]))
        wys = [((a + b) / 2, 0.0) for a, b in bays] + [(PIER_Y + 4.2, PLAT_Z), (THRONE_Y - off, PLAT_Z)]
        edge = Y_S - 0.5
        for yc, fz in wys:
            st.box((cx, (edge + yc - hw) / 2, (z_lo + z_hi) / 2), (ct, (yc - hw) - edge, z_hi - z_lo))
            st.box((cx, yc, (z_lo + wz0) / 2), (ct, WIN_W + 0.02, wz0 - z_lo))
            st.box((cx, yc, (wz1 + hw + z_hi) / 2), (ct, WIN_W + 0.02, z_hi - wz1 - hw))
            window_opening(st, trim, glass_e if s > 0 else glass_w, cx + s * ct / 2, cx, yc, wz0, wz1, WIN_W,
                           ct, s, None)
            if s > 0:
                wins.append(((NAVE_IN, yc), wz0, wz1 + hw * 0.7, WIN_W, fz))
            edge = yc + hw
        st.box((cx, (edge + Y_N + 0.5) / 2, (z_lo + z_hi) / 2), (ct, Y_N + 0.5 - edge, z_hi - z_lo))
        # pilaster strips on the throne-bay walls
        trim.box((s * (NAVE_IN - 0.1), Y_N - 0.3, VAULT_Z / 2), (0.3, 0.6, VAULT_Z))

    # ---------------------------------------------------------------- vault: barrel + transverse ribs
    nseg = 28
    vb = vault.bm
    rows = []
    for yv in (Y_S - 0.3, Y_N + 0.3):
        row = []
        for i in range(nseg + 1):
            a = math.pi * i / nseg
            row.append(vb.verts.new((VAULT_R * math.cos(a), yv, VAULT_Z + VAULT_R * math.sin(a))))
        rows.append(row)
    for i in range(nseg):
        vb.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    # outer shell over the vault (closes the volume for the sun's shadow)
    vault.box((0, (Y_S + Y_N) / 2, VAULT_Z + VAULT_R + 0.6), (2 * (COL_X + 0.8), Y_N - Y_S + 4, 0.8))
    for s in (-1, 1):
        vault.box((s * (NAVE_IN + 0.3), (Y_S + Y_N) / 2, VAULT_Z + 3.0), (0.6, Y_N - Y_S + 2, 4.4))
    for y in COLS_Y + [Y_S + 0.35]:
        sweep_ring(trim, "x", (0, y), VAULT_R - 0.42, 0.45, 0.9, VAULT_Z, seg=36)
    sweep_ring(trim, "x", (0, PIER_Y + 0.4), VAULT_R - 0.85, 0.9, 2.2, VAULT_Z, seg=40)     # great arch
    sweep_ring(gold, "x", (0, PIER_Y - 0.72), VAULT_R - 0.9, 0.06, 0.05, VAULT_Z, seg=40)
    # great arch: soffit wall down to the piers + mosaic on its face
    for s in (-1, 1):
        trim.box((s * (VAULT_R - 0.42), PIER_Y + 0.4, VAULT_Z / 2 + 4), (0.85, 2.2, VAULT_Z - 8))

    # ---------------------------------------------------------------- floor, inlays, steps, platform
    fl = Batch()
    fl.box((0, (Y_S + Y_N) / 2, -0.15), (2 * X_OUT, Y_N - Y_S + 6, 0.3))
    ff = fl.finish("Floor", M["floor"], C)
    por, gin, run = Batch(), Batch(), Batch()
    # inlaid opus-sectile runner down the aisle (pale marble, porphyry roundels, gold fillets): one flat
    # strip, the whole design is in its world-space material so it costs nothing
    rw = 3.0
    RUN_END = KNEEL[1] - 1.35
    run.box((0, (1.2 + RUN_END) / 2, 0.003), (rw, RUN_END - 1.2, 0.006))
    run.finish("Inlay_Runner", M["runner"], C)
    # a framing border of porphyry + gold around the runner's ends
    for y in (1.2, RUN_END):
        por.box((0, y, 0.004), (rw + 0.3, 0.22, 0.008))
        gin.box((0, y + 0.14 * (1 if y > 2 else -1), 0.005), (rw + 0.36, 0.04, 0.01))
    # the porphyry roundel (omphalion) at the kneel mark, ringed with gold and a pale marble annulus
    por.cyl((KNEEL[0], KNEEL[1], 0.005), 1.15, 0.01, seg=48)
    gin.cyl((KNEEL[0], KNEEL[1], 0.004), 1.25, 0.008, seg=48)
    run.__init__()
    run.cyl((KNEEL[0], KNEEL[1], 0.003), 1.6, 0.006, seg=48)
    run.finish("Inlay_Roundel_Marble", M["runner"], C)
    por.finish("Inlay_Porphyry", M["porphyry"], C)
    gin.finish("Inlay_Gold", M["gold_inlay"], C)
    # seven broad steps + platform + low dais
    stp = Batch()
    for i in range(STEP_N):
        y0 = STEP_Y0 + i * STEP_RUN
        top = (i + 1) * STEP_RISE
        stp.box((0, (y0 + Y_N) / 2, top / 2), (STEP_W - i * 0.0, Y_N - y0, top), bevel=0.015)
    # platform widens to the bay walls behind the cheeks
    stp.box((0, (PLAT_Y0 + 1.2 + Y_N) / 2, PLAT_Z / 2), (2 * NAVE_IN, Y_N - PLAT_Y0 - 1.2, PLAT_Z))
    stp.box((0, THRONE_Y + 0.25, PLAT_Z + DAIS_H / 4), (3.8, 3.0, DAIS_H / 2), bevel=0.02)
    stp.box((0, THRONE_Y + 0.1, PLAT_Z + DAIS_H / 2), (2.8, 2.2, DAIS_H), bevel=0.02)
    stp.finish("Throne_Steps", M["steps"], C)
    gs = Batch()
    for i in range(STEP_N):
        y0 = STEP_Y0 + i * STEP_RUN
        gs.box((0, y0 + 0.012, (i + 1) * STEP_RISE - 0.03), (STEP_W - 0.1, 0.03, 0.025))
    gs.box((0, THRONE_Y - 0.99, PLAT_Z + DAIS_H - 0.03), (2.76, 0.03, 0.03))
    gs.box((0, THRONE_Y - 1.25, PLAT_Z + DAIS_H / 2 - 0.02), (3.76, 0.03, 0.03))
    gs.finish("Steps_Gold_Nosing", M["gold_inlay"], C)

    st.finish("Walls", M["stone"], C)
    aw.finish("Walls_Aisle", M["stone_aisle"], C)
    bw.finish("Walls_Throne_Bay", M["stone_bay"], C)
    trim.finish("Stone_Trim", M["trim"], C)
    vault.finish("Vault", M["vault"], C)
    col.finish("Columns", M["column"], C, smooth=True)
    gold.finish("Gold_Details", M["gold"], C, smooth=True)
    mos.finish("Mosaic_Bands", M["mosaic"], C)
    g1 = glass_e.finish("Windows_Sunlit", M["glass"], Ca)
    g2 = glass_w.finish("Windows_Shade", M["glass_cool"], Ca)
    for g in (g1, g2):
        g.visible_shadow = False
    return wins, ff


def build_doors(C, Ca, M):
    """Two enormous bronze leaves with raised panels, iron strap hinges with pintles and ring pulls.
    Each leaf is parented to its hinge empty at the jamb (rotate Z to open into the hall)."""
    out = []
    lw = DOOR_W / 2
    for s, tag in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new(f"Door_Hinge_{tag}", None)
        piv.empty_display_type = "SINGLE_ARROW"
        piv.location = (s * lw, Y_S + 0.2, 0.0)
        piv["open_deg"] = 90.0 * (-s)
        C.objects.link(piv)
        bz, ir = Batch(), Batch()
        d = -s                       # local direction from the hinge to the meeting stile
        bz.box((d * lw / 2, 0, DOOR_H / 2), (lw - 0.03, 0.22, DOOR_H - 0.02))
        # raised panel frame: stiles + rails + panels
        rows = [(0.5, 2.2), (2.6, 4.6), (5.0, 7.0), (7.4, 9.0)]
        for z0, z1 in rows:
            bz.box((d * lw / 2, 0.13, (z0 + z1) / 2), (lw - 0.75, 0.06, z1 - z0 - 0.05), bevel=0.02)
            bz.box((d * lw / 2, 0.165, (z0 + z1) / 2), (lw - 1.05, 0.03, z1 - z0 - 0.35), bevel=0.01)
        bz.box((d * lw / 2, 0.12, 2.4), (lw - 0.2, 0.06, 0.16), bevel=0.01)
        # iron strap hinges (four long straps with split ends) + pintles on the hinge edge, ring pull
        for z in (1.0, 3.6, 6.2, 8.6):
            ir.box((d * lw * 0.36, 0.2, z), (lw * 0.72, 0.04, 0.2), bevel=0.01)
            ir.box((d * (lw * 0.72 + 0.1), 0.2, z + 0.09), (0.3, 0.04, 0.08), rot=(0, 22 * d, 0))
            ir.box((d * (lw * 0.72 + 0.1), 0.2, z - 0.09), (0.3, 0.04, 0.08), rot=(0, -22 * d, 0))
            ir.cyl((d * 0.02, 0.0, z), 0.11, 0.4, seg=10)
            for k in range(5):
                ir.sphere((d * (0.25 + k * lw * 0.13), 0.23, z), 0.04, seg=6, rings=4)
        ir.cyl((d * (lw - 0.45), 0.24, 3.9), 0.16, 0.06, rot=(90, 0, 0), seg=12)
        ir.cyl((d * (lw - 0.45), 0.29, 3.62), 0.26, 0.05, rot=(90, 0, 0), seg=16, r2=0.26)
        o1 = bz.finish(f"Door_Leaf_{tag}", M["bronze"], C)
        o2 = ir.finish(f"Door_Iron_{tag}", M["iron"], C)
        for o in (o1, o2):
            o.parent = piv
        out.append(piv)
    # bright daylight outside the doorway (seen when the doors open)
    et.uv_plane("Outside_Daylight", Ca, M["outside"], (0, Y_S - 6.0, 6), (30, 16), rot=(90, 0, 0))
    gr = Batch()
    gr.box((0, Y_S - 4.0, -0.1), (12, 8, 0.2))
    gr.finish("Outside_Steps", M["trim"], C)
    return out


def build_banner(C, M):
    ban = et.cloth_banner("Imperial_Banner", C, M["banner"], (0, Y_N + 0.75, 16.4), 3.6, 14.0,
                          facing="-y", sway=0.0, seed=2, subdiv=(10, 24))
    # iron rod + gold finials
    b = Batch()
    b.cyl((0, Y_N + 0.75, 16.5), 0.07, 4.4, rot=(0, 90, 0), seg=10)
    b.finish("Banner_Rod", M["iron"], C)
    g = Batch()
    for s in (-1, 1):
        g.sphere((s * 2.25, Y_N + 0.75, 16.5), 0.13, seg=10, rings=6)
    g.finish("Banner_Finials", M["gold"], C, smooth=True)
    return ban


def _candelabrum(ir, gd, wax, Ca, Cl, x, y, seed, energy=22.0):
    """Floor-standing iron candelabrum (~2.1 m): tripod feet, knopped stem, a curved crossbar of five
    drip-pans with ivory candles; painted candle flames (fx_fire) + one flickering light."""
    for k in range(3):
        a = math.radians(k * 120 + 15)
        ir.box((x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), 0.12), (0.42, 0.05, 0.05), rot=(0, -25, math.degrees(a)))
        ir.sphere((x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), 0.04), 0.05, seg=6, rings=4)
    ir.cyl((x, y, 1.0), 0.035, 1.9, seg=8)
    for z in (0.35, 1.05, 1.75):
        ir.sphere((x, y, z), 0.07, scale=(1, 1, 0.7), seg=8, rings=5)
    gd.cyl((x, y, 1.95), 0.09, 0.05, seg=10)
    ir.box((x, y, 1.98), (0.05, 1.0, 0.04))
    for k, dy in enumerate((-0.48, -0.24, 0.0, 0.24, 0.48)):
        zc = 2.0 + (0.12 if k == 2 else 0.05 if k in (1, 3) else 0.0)
        ir.cyl((x, y + dy, zc), 0.06, 0.025, seg=8)
        ir.cyl((x, y + dy, zc - 0.05), 0.015, 0.1, seg=6)
        hh = 0.22 - 0.03 * abs(k - 2)
        wax.cyl((x, y + dy, zc + hh / 2), 0.025, hh, seg=8)
        fx_fire.make_flame(f"Flame_Candle_{seed}_{k}", (x, y + dy, zc + hh), kind="candle", seed=seed * 5 + k,
                           light=False, coll=Ca)
    return fx_fire.fire_light(f"Candelabrum_{seed}", Cl, (x + 0.1 * (1 if x < 0 else -1), y, 2.35), energy,
                              radius=0.35, seed=seed, amount=0.15, shadow=False, jitter=0.0)


def fire_spot(L, target, size_deg=170.0, blend=0.8, spec=0.3):
    """Turn an fx_fire point light into a wide spot aimed at `target` (world): a hemisphere of fire light
    that does not light the wall right behind the fire. Flicker / jitter animation is kept."""
    L.data.type = "SPOT"
    L.data.spot_size = math.radians(size_deg)
    L.data.spot_blend = blend
    L.data.specular_factor = spec
    if hasattr(L.data, "show_cone"):
        L.data.show_cone = False
    L.rotation_euler = (Vector(target) - L.location).to_track_quat("-Z", "Y").to_euler()
    return L


def build_dressing(C, Ca, Cl, M):
    """Architectural richness for the aisles + practical warm light:
      * pilasters on the outer aisle walls, aligned with every column (base, shaft, capital)
      * a dark polished marble dado with a gold fillet along both aisle walls, above it a course of
        framed marble revetment panels (porphyry-brown / verde, gold frames) and a moulded string course;
        the plaster above carries a worn painted lattice (material) under a mosaic band
      * a dark burgundy tapestry with gold border hanging in every aisle bay
      * iron wall sconces with a painted fire (lib/fx_fire, torch kind) on every pilaster (no-shadow
        point lights, flicker)
      * throne bay: veined marble revetment around the platform (side walls + north wall) with gold fillet
      * two iron candelabra in the aisles beside the steps (candle flames)
      * four tall iron braziers (fx_fire brazier: licking flames, coal bed, embers): two at the foot of the
        steps (shadowed: warm practical key on the kneel mark), two on the platform behind the throne
        (no shadow, soft: warm under-light on the niche)."""
    tr, dd, gd, ir, rv, rg, wx, ma = (Batch() for _ in range(8))
    lights = []
    rnd = random.Random(11)
    for s in (-1, 1):
        xw = s * X_IN
        # dado + gold fillet
        dd.box((xw - s * 0.05, PIER_Y / 2, 0.85), (0.1, PIER_Y, 1.7), bevel=0.01)
        gd.box((xw - s * 0.11, PIER_Y / 2, 1.72), (0.03, PIER_Y, 0.04))
        # string courses under / over the tapestries + a slim mosaic band near the aisle ceiling
        tr.box((xw - s * 0.08, PIER_Y / 2, 3.2), (0.16, PIER_Y, 0.16), bevel=0.03)
        tr.box((xw - s * 0.05, PIER_Y / 2, 3.08), (0.1, PIER_Y, 0.08), bevel=0.02)
        tr.box((xw - s * 0.08, PIER_Y / 2, 9.0), (0.16, PIER_Y, 0.18), bevel=0.03)
        ma.box((xw - s * 0.02, PIER_Y / 2, 9.75), (0.04, PIER_Y, 0.7))
        tr.box((xw - s * 0.07, PIER_Y / 2, 10.17), (0.14, PIER_Y, 0.14), bevel=0.03)
        # revetment panels between the pilasters (two per bay, alternating marbles)
        stations = [Y_S] + COLS_Y + [PIER_Y]
        for bi, (y0, y1) in enumerate(zip(stations[:-1], stations[1:])):
            a0, a1 = y0 + (0.65 if y0 > Y_S else 0.2), y1 - (0.65 if y1 < PIER_Y else 0.2)
            mid = (a0 + a1) / 2
            for k, (p0, p1) in enumerate(((a0, mid - 0.06), (mid + 0.06, a1))):
                tgt = rv if (bi + k) % 2 == 0 else rg
                tgt.box((xw - s * 0.03, (p0 + p1) / 2, 2.38), (0.06, p1 - p0 - 0.16, 1.06))
                for zz in (1.83, 2.93):
                    gd.box((xw - s * 0.065, (p0 + p1) / 2, zz), (0.02, p1 - p0 - 0.08, 0.03))
                for yy in (p0 + 0.06, p1 - 0.06):
                    gd.box((xw - s * 0.065, yy, 2.38), (0.02, 0.03, 1.13))
                tr.box((xw - s * 0.04, (p0 + p1) / 2, 1.79), (0.08, p1 - p0, 0.06))
        for y in COLS_Y:
            px = xw - s * 0.17
            tr.box((px, y, AISLE_CEIL / 2), (0.34, 0.95, AISLE_CEIL), bevel=0.02)
            tr.box((xw - s * 0.24, y, 0.3), (0.48, 1.2, 0.6), bevel=0.03)
            tr.box((xw - s * 0.24, y, AISLE_CEIL - 0.9), (0.48, 1.2, 0.3), bevel=0.03)
            tr.box((xw - s * 0.3, y, AISLE_CEIL - 0.62), (0.6, 1.35, 0.26), bevel=0.03)
            # sconce: iron backplate, bracket, cup, painted fire
            sx = xw - s * 0.34
            ir.box((sx - s * 0.02, y, 3.5), (0.04, 0.32, 0.6), bevel=0.01)
            ir.box((sx - s * 0.2, y, 3.35), (0.4, 0.06, 0.06), rot=(0, s * 25, 0))
            ir.cyl((sx - s * 0.4, y, 3.55), 0.07, 0.18, r2=0.15, seg=8)
            gd.cyl((sx - s * 0.4, y, 3.65), 0.155, 0.03, seg=8)
            nm = f"Sconce_{'E' if s > 0 else 'W'}_{int(y):02d}"
            fx_fire.make_flame("Flame_" + nm, (sx - s * 0.4, y, 3.62), kind="torch", size=0.26, seed=int(y) + s * 50,
                               light=False, coll=Ca, embers=3)
            L = fx_fire.fire_light(nm, Cl, (sx - s * 0.5, y, 3.95), 30.0, radius=0.3, seed=int(y) + s, amount=0.2,
                                   shadow=False, jitter=0.01)
            lights.append(L)
        # tapestries in every aisle bay (not the door bay)
        for k, y in enumerate((9.0, 15.0, 21.0, 27.0, 33.0, 39.0, 45.0)):
            et.cloth_banner(f"Tapestry_{'E' if s > 0 else 'W'}_{k + 1}", C, M["tapestry"],
                            (xw - s * 0.14, y, 8.4), 2.2, 5.2, facing="-x" if s > 0 else "x", sway=0.0,
                            seed=k + 3 * s, subdiv=(6, 6))
            ir.cyl((xw - s * 0.16, y, 8.45), 0.04, 2.6, rot=(90, 0, 0), seg=6)
        # aisle end wall (faces the nave bay south of the great pier): revetment too
        ex0, ex1 = COL_X + 1.35, X_IN - 0.25
        rg.box((s * (ex0 + ex1) / 2, PIER_Y - 0.03, 2.38), (ex1 - ex0, 0.06, 1.06))
        tr.box((s * (ex0 + ex1) / 2, PIER_Y - 0.05, 1.79), (ex1 - ex0 + 0.1, 0.1, 0.06))
        dd.box((s * (ex0 + ex1) / 2, PIER_Y - 0.05, 0.85), (ex1 - ex0 + 0.1, 0.1, 1.7), bevel=0.01)
        tr.box((s * (ex0 + ex1) / 2, PIER_Y - 0.08, 3.2), (ex1 - ex0 + 0.1, 0.16, 0.16), bevel=0.03)
        # throne-bay walls: a pair of tall pilasters + a sconce each side of the platform
        for y in (51.5, 58.6):
            tr.box((s * (NAVE_IN - 0.15), y, VAULT_Z / 2), (0.3, 0.9, VAULT_Z), bevel=0.02)
        # veined marble revetment around the platform (dark, so the brazier light doesn't flood beige
        # stone), gold fillet + moulded cap at 3.8 m
        top = PLAT_Z + 2.4
        for y0, y1, z0 in ((PIER_Y + 1.75, 51.0, 0.0), (52.0, PLAT_Y0 + 1.2, 0.0), (PLAT_Y0 + 1.2, 58.1, PLAT_Z),
                           (59.1, Y_N - 0.05, PLAT_Z)):
            red = y1 < 58.5 and y0 > 51.5
            tgt = rv if red else rg
            tgt.box((s * (NAVE_IN - 0.03), (y0 + y1) / 2, (z0 + top) / 2), (0.06, y1 - y0, top - z0))
            gd.box((s * (NAVE_IN - 0.065), (y0 + y1) / 2, top - 0.1), (0.02, y1 - y0, 0.03))
            tr.box((s * (NAVE_IN - 0.06), (y0 + y1) / 2, top + 0.05), (0.12, y1 - y0, 0.1), bevel=0.02)
            if red:
                # the big porphyry faces beside the platform read as flat dark-red wedges from the floor:
                # break them into framed, book-matched panels over a dark plinth, with stone stiles between
                # (relief that catches the sconce + brazier light) and gold fillets inside every frame
                zb = PLAT_Z + 0.55
                dd.box((s * (NAVE_IN - 0.05), (y0 + y1) / 2, (z0 + zb) / 2), (0.1, y1 - y0, zb - z0), bevel=0.01)
                tr.box((s * (NAVE_IN - 0.07), (y0 + y1) / 2, zb + 0.03), (0.14, y1 - y0, 0.07), bevel=0.02)
                n = max(1, round((y1 - y0) / 1.15))
                pw = (y1 - y0) / n
                for k in range(n + 1):
                    tr.box((s * (NAVE_IN - 0.07), y0 + k * pw, (zb + top) / 2), (0.14, 0.16, top - zb - 0.02),
                           bevel=0.02)
                for k in range(n):
                    yc = y0 + (k + 0.5) * pw
                    for zz in (zb + 0.2, top - 0.3):
                        gd.box((s * (NAVE_IN - 0.07), yc, zz), (0.02, pw - 0.42, 0.03))
                    for yy in (yc - pw / 2 + 0.22, yc + pw / 2 - 0.22):
                        gd.box((s * (NAVE_IN - 0.07), yy, (top + zb) / 2 - 0.05), (0.02, 0.03, top - zb - 0.47))
                    # a small gold roundel in the middle of each panel
                    gd.cyl((s * (NAVE_IN - 0.075), yc, (top + zb) / 2 - 0.05), 0.09, 0.025, rot=(0, 90, 0), seg=16)
        nx0, nx1 = 5.4 / 2 + 0.5, NAVE_IN
        rg.box((s * (nx0 + nx1) / 2, Y_N - 0.03, (PLAT_Z + top) / 2), (nx1 - nx0, 0.06, top - PLAT_Z))
        gd.box((s * (nx0 + nx1) / 2, Y_N - 0.065, top - 0.1), (nx1 - nx0, 0.02, 0.03))
        tr.box((s * (nx0 + nx1) / 2, Y_N - 0.06, top + 0.05), (nx1 - nx0, 0.12, 0.1), bevel=0.02)
        sx = s * (NAVE_IN - 0.05)
        ir.box((sx, 55.2, PLAT_Z + 2.6), (0.04, 0.32, 0.6), bevel=0.01)
        ir.cyl((sx - s * 0.32, 55.2, PLAT_Z + 2.65), 0.07, 0.18, r2=0.15, seg=8)
        ir.box((sx - s * 0.16, 55.2, PLAT_Z + 2.45), (0.34, 0.06, 0.06), rot=(0, s * 25, 0))
        nm = f"Sconce_Bay_{'E' if s > 0 else 'W'}"
        fx_fire.make_flame("Flame_" + nm, (sx - s * 0.32, 55.2, PLAT_Z + 2.72), kind="torch", size=0.26,
                           seed=7 + s * 3, light=False, coll=Ca, embers=3)
        lights.append(fx_fire.fire_light(nm, Cl, (sx - s * 0.5, 55.2, PLAT_Z + 3.05), 12.0, radius=0.45, seed=7 + s,
                                         amount=0.2, shadow=False, jitter=0.01))
    # candelabra in the aisles beside the steps (the west one is the background of CAM_Side_85)
    lights.append(_candelabrum(ir, gd, wx, Ca, Cl, -7.7, 46.5, 1, energy=14.0))
    lights.append(_candelabrum(ir, gd, wx, Ca, Cl, 7.7, 43.3, 2, energy=14.0))
    # braziers
    for tag, (bx, byy, bz, e, shad, rad) in (("Steps_W", (-4.2, 44.0, 0.0, 230.0, True, 0.45)),
                                             ("Steps_E", (4.2, 44.0, 0.0, 230.0, True, 0.45)),
                                             ("Dais_W", (-3.2, 59.0, PLAT_Z, 80.0, False, 0.6)),
                                             ("Dais_E", (3.2, 59.0, PLAT_Z, 80.0, False, 0.6))):
        H = 1.05
        for k in range(3):
            a = math.radians(k * 120 + 30)
            ir.box((bx + 0.2 * math.cos(a), byy + 0.2 * math.sin(a), bz + H / 2), (0.05, 0.05, H + 0.1),
                   rot=(-math.degrees(math.sin(a)) * 0.25, math.degrees(math.cos(a)) * 0.25, 0))
            ir.sphere((bx + 0.34 * math.cos(a), byy + 0.34 * math.sin(a), bz + 0.04), 0.07, seg=6, rings=4)
        ir.cyl((bx, byy, bz + 0.45), 0.24, 0.04, seg=10)                              # lower ring
        ir.cyl((bx, byy, bz + H + 0.12), 0.18, 0.3, r2=0.48, seg=12)                 # bowl
        gd.cyl((bx, byy, bz + H + 0.29), 0.5, 0.05, seg=16)                         # gold rim
        fx_fire.make_flame(f"Flame_Brazier_{tag}", (bx, byy, bz + H + 0.27), kind="brazier", size=0.6,
                           seed=rnd.randint(1, 90), light=False, coll=Ca)
        L = fx_fire.fire_light(f"Brazier_{tag}", Cl, (bx, byy, bz + H + 0.75), e, color=(1.0, 0.55, 0.26),
                               radius=rad, seed=len(lights), amount=0.18, shadow=shad, jitter=0.02)
        if tag.startswith("Steps"):
            # a bare point light 1 m from the arcade threw a hard oval hotspot up the column / pier behind
            # each brazier and hard near-white pools (mirrored glints) on the polished steps: aim it as a
            # broad, fully feathered cone at the kneel mark: the roundel and the figures on it get the warm
            # key, the stone behind the brazier and the near ends of the steps only its soft falloff
            # (no specular: even a faint glint mirrors the whole 230 W sphere as a pale disc in the polished
            # risers / treads; the brazier still reads in the floor through the screen-space reflections)
            fire_spot(L, (KNEEL[0], KNEEL[1] + 0.6, 0.5), size_deg=150, blend=1.0, spec=0.0)
        else:
            L.data.specular_factor = 0.3
        lights.append(L)
    for tag in ("W", "E"):
        # soft, low, shadowless warm glow so the stone behind each step brazier is not dead black
        s = -1 if tag == "W" else 1
        lights.append(fx_fire.fire_light(f"Brazier_Steps_{tag}_Back", Cl, (s * 4.3, 44.0, 1.5), 5.0,
                                         color=(1.0, 0.5, 0.22), radius=1.2, seed=31 + s, amount=0.15,
                                         shadow=False, jitter=0.0))
        lights[-1].data.specular_factor = 0.0
    tr.finish("Aisle_Pilasters", M["trim"], C)
    dd.finish("Aisle_Dado", M["dado"], C)
    gd.finish("Dressing_Gold", M["gold"], C, smooth=True)
    ir.finish("Dressing_Iron", M["iron"], C)
    rv.finish("Revetment_Porphyry", M["revet"], C)
    rg.finish("Revetment_Verde", M["revet_green"], C)
    wx.finish("Candles_Wax", M["wax"], C)
    ma.finish("Aisle_Mosaic", M["mosaic_aisle"], C)
    return lights


def _prism_xz(b, pts, y0, y1):
    """Extrude a closed outline given in the x-z plane (list of (x, z)) between y0 and y1."""
    bm = b.bm
    fr = [bm.verts.new((x, y0, z)) for x, z in pts]
    bk = [bm.verts.new((x, y1, z)) for x, z in pts]
    fs = [bm.faces.new(fr), bm.faces.new(list(reversed(bk)))]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        fs.append(bm.faces.new((fr[j], fr[i], bk[i], bk[j])))
    bmesh.ops.recalc_face_normals(bm, faces=fs)


def _prism_xz_bevel(b, pts, y0, y1, bevel=0.02):
    """_prism_xz with bevelled edges (built in a scratch bmesh, then merged into the batch)."""
    tmp = Batch()
    _prism_xz(tmp, pts, y0, y1)
    bm = tmp.bm
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5,
                    clamp_overlap=True)
    vmap = {v: b.bm.verts.new(v.co) for v in bm.verts}
    for f in bm.faces:
        try:
            b.bm.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            pass
    bm.free()


def _band_xz(b, outer, inner, y0, y1):
    """A rim band between two matching closed outlines (same point count) in the x-z plane, extruded
    y0..y1: front + back faces of the band and its outer side (the inner side is hidden by the slab)."""
    bm = b.bm
    n = len(outer)
    fo = [bm.verts.new((x, y0, z)) for x, z in outer]
    fi = [bm.verts.new((x, y0, z)) for x, z in inner]
    bo = [bm.verts.new((x, y1, z)) for x, z in outer]
    bi = [bm.verts.new((x, y1, z)) for x, z in inner]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs.append(bm.faces.new((fo[i], fo[j], fi[j], fi[i])))
        fs.append(bm.faces.new((bi[i], bi[j], bo[j], bo[i])))
        fs.append(bm.faces.new((fo[j], fo[i], bo[i], bo[j])))
    bmesh.ops.recalc_face_normals(bm, faces=fs)


def _mirror_outline(half):
    """half: (x >= 0, z) points from the bottom right up to the apex at x = 0 -> full closed outline."""
    right = list(half)
    left = [(-x, z) for x, z in reversed(half) if x > 1e-6]
    return right + left


def build_throne(C, M):
    """Dark carved wood, blackened iron, restrained gold. A tall imperial back with an ogee crest rising
    to a spike, flared 'ears' at the shoulders and a gold outline around the whole silhouette; tall
    square side posts with stepped capitals, iron spires and gold orb finials; scrolled arms on turned
    balusters; claw feet; a sun-disc device on the crest. Low-poly silhouettes built for the ink line.
    Faces -y (down the aisle). Returns the seat point (unchanged height)."""
    w, ir, gd, cu, gm = Batch(), Batch(), Batch(), Batch(), Batch()
    x0, y0, z0 = 0.0, THRONE_Y, PLAT_Z + DAIS_H
    W = 1.5
    # plinth (two steps) + seat box
    w.box((x0, y0 + 0.05, z0 + 0.06), (W + 0.4, 1.3, 0.12), bevel=0.02)
    w.box((x0, y0 + 0.04, z0 + 0.17), (W + 0.16, 1.16, 0.1), bevel=0.02)
    w.box((x0, y0 + 0.02, z0 + 0.36), (W - 0.06, 0.95, 0.28), bevel=0.02)
    gd.box((x0, y0 - 0.465, z0 + 0.49), (W - 0.1, 0.02, 0.03))
    # carved front apron: a row of small round-headed blind arches (posts + cap)
    for i in range(7):
        xx = x0 - 0.54 + i * 0.18
        w.box((xx, y0 - 0.47, z0 + 0.34), (0.05, 0.04, 0.22), bevel=0.008)
    w.box((x0, y0 - 0.47, z0 + 0.25), (W - 0.2, 0.04, 0.04), bevel=0.006)
    # back: the tall carved silhouette (ogee crest to a spike, flared ears)
    by = y0 + 0.45
    # crown-like crest: flared ears, a spike over each post line, a lower saddle, the tall central spike
    half = [(0.66, 0.42), (0.66, 2.25), (0.86, 2.5), (0.88, 2.64), (0.74, 2.62), (0.6, 2.74), (0.5, 3.38),
            (0.42, 3.04), (0.3, 3.1), (0.18, 3.3), (0.09, 3.62), (0.04, 3.95), (0.0, 4.25)]
    # layered, bevelled back so it reads as carved timber from every side (not a flat cut-out):
    #   core slab 0.26 m thick -> a gold rim band around the front half of the silhouette (from behind the
    #   back reads as dark timber, not a gold plate) -> a raised front frame on the
    #   crest -> on the back a stepped, inset back panel with a gold boss
    out = _mirror_outline([(x, z0 + z) for x, z in half])
    _prism_xz_bevel(w, [(x0 + x, z) for x, z in out], by - 0.1, by + 0.16, bevel=0.035)
    halfg = [(x + 0.05 * (1 if x > 0.01 else 0), z + (0.06 if z > 3.0 else 0.0)) for x, z in half]
    halfg[0] = (halfg[0][0], 0.5)
    outg = _mirror_outline([(x, z0 + z) for x, z in halfg])
    outi = _mirror_outline([(x - 0.012 * (1 if x > 0.01 else 0), z0 + z - (0.012 if z > 3.0 else 0.0)) for x, z in half])
    outi[0] = (outi[0][0], z0 + 0.5)
    outi[-1] = (outi[-1][0], z0 + 0.5)
    _band_xz(gd, [(x0 + x, z) for x, z in outg], [(x0 + x, z) for x, z in outi], by - 0.085, by - 0.01)
    # raised crest frame (front): the crest outline scaled in toward its centre, standing proud 4 cm
    cz = 2.95
    halfc = [(x * 0.8, cz + (z - cz) * 0.82) for x, z in half if z > 2.4]
    halfc = [(0.6, 2.47)] + halfc
    _prism_xz_bevel(w, [(x0 + x, z0 + z) for x, z in _mirror_outline(halfc)], by - 0.15, by - 0.09, bevel=0.015)
    # back: two stepped inset panels + a gold boss (seen from behind the throne, CAM_Reverse_28)
    for k, (sc_, t) in enumerate(((0.86, 0.05), (0.7, 0.09))):
        halfb = [(x * sc_, 1.9 + (z - 1.9) * sc_) for x, z in half]
        halfb[0] = (halfb[0][0], 0.55 + 0.1 * k)
        _prism_xz_bevel(w, [(x0 + x, z0 + z) for x, z in _mirror_outline(halfb)], by + 0.15, by + 0.16 + t,
                        bevel=0.012)
    gd.sphere((x0, by + 0.27, z0 + 2.95), 0.1, scale=(1, 0.5, 1), seg=12, rings=6)
    gd.box((x0, by + 0.26, z0 + 1.6), (0.035, 0.03, 1.6))
    # upholstered inner panel with a round-arched head (burgundy), framed by an iron fillet
    ph = [(0.46, 0.62), (0.46, 1.95)] + [(0.46 * math.cos(a), 1.95 + 0.46 * math.sin(a))
                                        for a in (math.radians(d) for d in (20, 45, 70))] + [(0.0, 2.41)]
    _prism_xz(cu, [(x0 + x, z0 + z) for x, z in _mirror_outline(ph)], by - 0.135, by - 0.095)
    ph2 = [(x * 1.09 + (0.0), z * 1.0) for x, z in ph]
    ph2 = [(0.5, 0.58)] + [(x, z + (0.04 if z > 1.9 else 0)) for x, z in ph2[1:]]
    _prism_xz(w, [(x0 + x, z0 + z) for x, z in _mirror_outline(ph2)], by - 0.115, by - 0.1)
    # crest device: gold sun disc with eight rays, iron ring behind
    dz = z0 + 2.95
    # (matte gold: it sits in the throne's pool of sun, a specular gold would blow out to white)
    w.cyl((x0, by - 0.16, dz), 0.27, 0.03, rot=(90, 0, 0), seg=20)
    ir.cyl((x0, by - 0.18, dz), 0.11, 0.02, rot=(90, 0, 0), seg=16)
    gm.cyl((x0, by - 0.19, dz), 0.075, 0.03, rot=(90, 0, 0), seg=16, r2=0.05)
    for k in range(8):
        a = k * 45.0
        r = 0.2
        gm.box((x0 + r * math.sin(math.radians(a)), by - 0.18, dz + r * math.cos(math.radians(a))),
               (0.035, 0.02, 0.13 if k % 2 == 0 else 0.08), rot=(0, a, 0))
    gd.cyl((x0, by, z0 + 4.33), 0.05, 0.16, r2=0.0, seg=6)                 # spike tip
    gd.sphere((x0, by, z0 + 4.24), 0.06, seg=8, rings=5)
    for s in (-1, 1):
        gd.sphere((x0 + s * 0.5, by, z0 + 3.42), 0.05, seg=8, rings=5)
    # side posts: tall square posts, stepped capital, iron spire, gold orb finial
    for s in (-1, 1):
        px = x0 + s * 0.82
        w.box((px, by - 0.04, z0 + 1.45), (0.2, 0.28, 2.9), bevel=0.02)
        w.box((px, by - 0.04, z0 + 0.22), (0.28, 0.36, 0.44), bevel=0.02)
        ir.box((px, by - 0.04, z0 + 2.95), (0.28, 0.36, 0.1), bevel=0.01)
        ir.box((px, by - 0.04, z0 + 3.05), (0.22, 0.3, 0.1), bevel=0.01)
        ir.cyl((px, by - 0.04, z0 + 3.38), 0.13, 0.56, r2=0.02, seg=4, rot=(0, 0, 45))
        gd.sphere((px, by - 0.04, z0 + 3.72), 0.085, seg=10, rings=6)
        gd.box((px, by - 0.04 - 0.145, z0 + 2.3), (0.12, 0.02, 0.12), rot=(0, 45, 0))   # gold lozenge
        # arm: carved side panel, armrest, scroll terminal on a turned baluster
        ax = x0 + s * 0.84
        w.box((ax, y0 - 0.02, z0 + 0.66), (0.14, 0.86, 0.36), bevel=0.02)
        w.box((ax, y0 - 0.08, z0 + 0.92), (0.22, 1.02, 0.1), bevel=0.02)
        ir.box((ax, y0 - 0.08, z0 + 0.975), (0.24, 1.04, 0.02))
        w.cyl((ax, y0 - 0.6, z0 + 0.93), 0.12, 0.24, rot=(0, 90, 0), seg=12)          # scroll
        gd.cyl((ax + s * 0.125, y0 - 0.6, z0 + 0.93), 0.08, 0.02, rot=(0, 90, 0), seg=12)
        bx, byy = ax, y0 - 0.52
        w.cyl((bx, byy, z0 + 0.28), 0.09, 0.18, seg=10)
        w.sphere((bx, byy, z0 + 0.5), 0.1, scale=(1, 1, 1.3), seg=10, rings=6)
        w.cyl((bx, byy, z0 + 0.72), 0.05, 0.2, seg=8)
        gd.cyl((bx, byy, z0 + 0.62), 0.07, 0.03, seg=10)
        # claw feet (iron) front + back
        for fy in (y0 - 0.5, by - 0.04):
            ir.sphere((ax, fy - 0.03, z0 + 0.07), 0.12, scale=(1.0, 1.3, 0.6), seg=8, rings=4)
    # iron straps across the back of the frame
    for z in (z0 + 0.62, z0 + 2.2):
        ir.box((x0, by + 0.27, z), (1.1, 0.03, 0.08))
        for sx_ in (-0.45, 0.0, 0.45):
            gd.sphere((x0 + sx_, by + 0.29, z), 0.03, seg=6, rings=4)
    # iron spine up the back of the crest to the spike + carved cross-bands (break the flat back faces)
    ir.box((x0, by + 0.27, z0 + 3.2), (0.045, 0.03, 1.5))
    for zz, ww in ((z0 + 2.62, 1.0), (z0 + 3.05, 0.62), (z0 + 1.4, 1.0)):
        w.box((x0, by + 0.255, zz), (ww, 0.04, 0.07), bevel=0.01)
    # burgundy seat cushion
    cu.box((x0, y0 - 0.03, z0 + 0.545), (W - 0.36, 0.86, 0.11), bevel=0.04)
    gd.box((x0, y0 - 0.465, z0 + 0.545), (W - 0.4, 0.015, 0.02))
    w.finish("Throne_Wood", M["wood"], C)
    ir.finish("Throne_Iron", M["iron"], C)
    gd.finish("Throne_Gold", M["gold"], C)
    gm.finish("Throne_Sun_Device", M["gold_matte"], C)
    cu.finish("Throne_Cushions", M["cushion"], C)
    return (x0, y0 - 0.05, z0 + 0.59)


def build_shafts(Ca, M, wins):
    """Fake volumetric daylight: for each sunlit window, two crossed cards along the diagonals of the prism
    swept from the window rectangle along the sun direction down to the floor (UV u across, v along;
    per-face attribute 'amt' = density), plus dust motes inside the prism."""
    d = SUN_DIR.normalized()
    me_v, me_f, me_uv, amts = [], [], [], []
    rnd = random.Random(4)
    dust = Batch()
    # per-window density: uneven, like real dust in the air; the bay over the doors gets no card (it would
    # sit right on top of the doors camera) and the kneel / throne shafts are the strongest
    for (xf, yc), z0, z1, w, floor_z in wins:
        if yc < 5.0:
            continue
        amt = 1.25 if abs(yc - (KNEEL[1] - 0.5)) < 1.5 or floor_z > 0 else rnd.choice((0.35, 0.6, 0.9, 1.0))
        corners = [Vector((xf, yc - w / 2, z0)), Vector((xf, yc + w / 2, z0)),
                   Vector((xf, yc + w / 2, z1)), Vector((xf, yc - w / 2, z1))]
        ends = [c + d * ((c.z - floor_z) / -d.z) for c in corners]
        # an inner core card along the shaft's diagonal for density
        for (a, b) in ((0, 2), (1, 3)):
            base = len(me_v)
            me_v += [corners[a], corners[b], ends[b], ends[a]]
            me_f.append((base, base + 1, base + 2, base + 3))
            me_uv.append(((0, 0), (1, 0), (1, 1), (0, 1)))
            amts.append(amt)
        # dust motes: random points inside the prism
        L = (corners[0].z - floor_z) / -d.z
        for _ in range(int(90 * amt)):
            p = corners[0].lerp(corners[1], rnd.random())
            p = p + (corners[3] - corners[0]) * rnd.random()
            p = p + d * (L * rnd.uniform(0.05, 0.95))
            dust.sphere(tuple(p), rnd.uniform(0.005, 0.012), seg=4, rings=3)
    me = bpy.data.meshes.new("Light_Shafts")
    me.from_pydata([tuple(v) for v in me_v], [], me_f)
    uvl = me.uv_layers.new()
    for p, uvs in zip(me.polygons, me_uv):
        for k, li in enumerate(p.loop_indices):
            uvl.data[li].uv = uvs[k]
    att = me.attributes.new("amt", "FLOAT", "FACE")
    att.data.foreach_set("value", amts)
    me.materials.append(M["shaft"])
    o = bpy.data.objects.new("Light_Shafts", me)
    Ca.objects.link(o)
    o.visible_shadow = False
    # a sprinkle of fainter motes drifting in the dark nave (catch no light, just a hint of air)
    for _ in range(160):
        dust.sphere((rnd.uniform(-4, 4), rnd.uniform(9, 46), rnd.uniform(1.0, 9)), rnd.uniform(0.006, 0.012),
                    seg=4, rings=3)
    du = dust.finish("Dust_Motes", M["dust"], Ca)
    du.visible_shadow = False
    # slow drift: one key + noise modifiers on location
    du.keyframe_insert("location", frame=1)
    for i, fc in enumerate(et.fcurves_of(du)):
        mod = fc.modifiers.new("NOISE")
        mod.scale = 120.0
        mod.strength = 0.25 if fc.array_index < 2 else 0.12
        mod.phase = i * 3.7
    return o, du


def build_marks(Cm, throne_seat):
    def mk(name, loc, rot_z=0.0, kind="ARROWS", size=0.5):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = loc
        e.rotation_euler = (0, 0, math.radians(rot_z))
        Cm.objects.link(e)
        return e

    marks = {}
    # throne faces -y; a figure's facing in the marks is their local -Y
    marks["THRONE_SEAT"] = mk("THRONE_SEAT", throne_seat, 0)
    marks["ADRIAN_MARK"] = mk("ADRIAN_MARK", (-1.9, THRONE_Y - 0.4, PLAT_Z), 0)       # emperor's right hand
    marks["KNEEL_MARK"] = mk("KNEEL_MARK", KNEEL, 180)                                 # kneels facing the throne
    marks["DOOR_MARK"] = mk("DOOR_MARK", (0.0, Y_S + 2.0, 0.0), 180)
    i = 1
    for s in (-1, 1):
        for y in (21.0, 27.0, 33.0, 39.0):
            # between the pillars, facing across the aisle
            marks[f"GUARD_{i:02d}"] = mk(f"GUARD_{i:02d}", (s * COL_X, y, 0.0), -90 * s)
            i += 1
    return marks


def _capsule(b, x, y, z0, h, r, seg=12):
    b.cyl((x, y, z0 + h / 2), r, max(0.01, h - 2 * r), seg=seg)
    b.sphere((x, y, z0 + r), r, seg=seg, rings=6)
    b.sphere((x, y, z0 + h - r), r, seg=seg, rings=6)


def build_proxies(Cp, M, marks):
    """Scale stand-ins (hide for final): a 2.13 m man kneeling at KNEEL_MARK (head top ~1.55 m),
    a 1.83 m man seated on the throne, a 1.78 m standing figure for the side two-shot, 8 guards."""
    hero, other, cloak, steel = Batch(), Batch(), Batch(), Batch()
    kx, ky, _ = KNEEL
    # kneeling 2.13 m: torso+head capsule on the knees, thigh down to one knee, other foot forward
    _capsule(hero, kx, ky + 0.15, 0.45, 1.10, 0.27)
    hero.sphere((kx, ky + 0.05, 1.42), 0.13, scale=(1.0, 1.05, 1.2), seg=10, rings=6)
    hero.cyl((kx - 0.2, ky + 0.0, 0.25), 0.13, 0.5, rot=(20, 0, 0), seg=8)           # kneeling thigh
    hero.cyl((kx - 0.2, ky - 0.3, 0.07), 0.1, 0.6, rot=(90, 0, 0), seg=8)            # shin on the floor
    hero.cyl((kx + 0.2, ky + 0.25, 0.28), 0.13, 0.55, rot=(-80, 0, 0), seg=8)        # forward thigh
    hero.cyl((kx + 0.2, ky + 0.5, 0.26), 0.1, 0.5, seg=8)                            # forward shin
    # seated 1.83 m on the throne
    sx, sy, sz = marks["THRONE_SEAT"].location
    _capsule(other, sx, sy + 0.18, sz, 0.95, 0.22)
    other.sphere((sx, sy + 0.12, sz + 0.82), 0.11, scale=(1, 1.05, 1.2), seg=10, rings=6)
    for s in (-1, 1):
        other.cyl((sx + s * 0.13, sy - 0.2, sz + 0.06), 0.09, 0.5, rot=(90, 0, 0), seg=8)
        other.cyl((sx + s * 0.13, sy - 0.45, sz - 0.24), 0.07, 0.5, seg=8)
    # 1.78 m standing (Adrian) near the kneel mark for the profile two-shot
    _capsule(other, kx, ky + 1.3, 0.0, 1.78, 0.2)
    # 1.78 m at ADRIAN_MARK too
    ax, ay, az = marks["ADRIAN_MARK"].location
    _capsule(other, ax, ay, az, 1.78, 0.2)
    # guards: 1.82 m, cloak, helmet, tall spear
    for i in range(1, 9):
        g = marks[f"GUARD_{i:02d}"]
        x, y, _ = g.location
        inward = -1 if x > 0 else 1
        x += inward * 1.0
        cloak.cyl((x, y, 0.75), 0.3, 1.5, r2=0.22, seg=10)
        _capsule(steel, x, y, 0.9, 0.75, 0.21)
        steel.sphere((x, y, 1.72), 0.15, scale=(1, 1, 0.95), seg=10, rings=6)
        steel.cyl((x + inward * 0.35, y, 1.3), 0.022, 2.6, seg=6)
        steel.cyl((x + inward * 0.35, y, 2.7), 0.05, 0.32, r2=0.0, seg=6)
    hero.finish("Standin_Aldric_213_Kneel", M["proxy_hero"], Cp, smooth=True)
    other.finish("Standin_Seated_183_Standing_178", M["proxy"], Cp, smooth=True)
    cloak.finish("Standin_Guards_Cloak", M["guard_cloak"], Cp, smooth=True)
    steel.finish("Standin_Guards_Steel", M["guard_steel"], Cp, smooth=True)


def build_world(sc):
    """Interior: no sky seen; a very dim neutral-warm ambient so the shadow side keeps its painted colour."""
    w = bpy.data.worlds.new("ThroneRoom_Ambient")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.05, 0.045, 0.042, 1)
    bg.inputs["Strength"].default_value = 0.25
    return w


def build_lights(Cl):
    sd = bpy.data.lights.new("Sun_Daylight", "SUN")
    sd.energy = 5.0
    sd.color = (1.0, 0.9, 0.76)
    sd.angle = math.radians(2.6)          # soft penumbra: the floor pools fall off instead of cutting out
    k = bpy.data.objects.new("Sun_Daylight", sd)
    Cl.objects.link(k)
    k.rotation_euler = SUN_DIR.to_track_quat("-Z", "Y").to_euler()
    # cool skylight bounce from the west clerestory + floor bounce (no shadows) for the shadow side
    fd = bpy.data.lights.new("Fill_Skylight", "SUN")
    fd.energy = 0.35
    fd.color = (0.62, 0.68, 0.82)
    fd.angle = math.radians(30)
    fd.use_shadow = False
    f = bpy.data.objects.new("Fill_Skylight", fd)
    Cl.objects.link(f)
    f.rotation_euler = Vector((0.7, -0.3, -0.65)).to_track_quat("-Z", "Y").to_euler()
    # warm bounce up from the sunlit floor patches into the nave (area light at floor level, pointing up)
    bd = bpy.data.lights.new("Bounce_Floor", "AREA")
    bd.energy = 350
    bd.color = (1.0, 0.82, 0.62)
    bd.shape = "RECTANGLE"
    bd.size, bd.size_y = 8.0, 44.0
    bd.use_shadow = False
    b = bpy.data.objects.new("Bounce_Floor", bd)
    Cl.objects.link(b)
    b.location = (-1.5, 26.0, 0.3)
    b.rotation_euler = (math.radians(180), 0, 0)
    # the banner: a warm, fairly tight spot from low in the nave (motivated by the braziers at the foot of
    # the steps) so the throne throws its carved silhouette up onto the cloth; soft-edged so the niche
    # around the banner falls off into shadow instead of being flooded
    nd = bpy.data.lights.new("Fill_Banner", "SPOT")
    nd.energy = 9000
    nd.color = (1.0, 0.74, 0.52)
    nd.spot_blend = 0.5
    nd.shadow_soft_size = 0.35
    nd.use_shadow = True
    n = bpy.data.objects.new("Fill_Banner", nd)
    Cl.objects.link(n)
    n.location = (0.0, 44.0, 5.2)
    n.rotation_euler = (Vector((0, Y_N + 0.7, 10.2)) - n.location).to_track_quat("-Z", "Y").to_euler()
    # elliptical cone (object scale shapes the spot): tall enough for the 14 m banner, narrow across
    nd.spot_size = math.radians(48)
    n.scale = (0.33, 1.0, 1.0)
    # warm bounce up into the vault (the sunlit floor pools reflecting upward): an upward-facing area light
    # just under the cornice so the ribs and the barrel pick up a soft gradient (brightest near the crown)
    vd = bpy.data.lights.new("Bounce_Vault", "AREA")
    vd.energy = 2600
    vd.color = (1.0, 0.8, 0.6)
    vd.shape = "RECTANGLE"
    vd.size, vd.size_y = 4.0, 48.0
    vd.use_shadow = False
    v = bpy.data.objects.new("Bounce_Vault", vd)
    Cl.objects.link(v)
    v.location = (0.0, 28.0, 12.0)
    v.rotation_euler = (math.radians(180), 0, 0)          # area lights emit along -Z: point it up
    return k, f, b, n, v


# landscape 16:9 cameras: (lens, location, look-at). The first four are the original names (kept).
CAM_SPECS = {
    # from just inside the doors, a little left of the axis and low: the clerestory shafts read as a row of
    # separate diagonal bars (on the axis they would all line up into one beam), the runner leads the eye
    "CAM_Doors_24": (24, (-1.7, Y_S + 1.8, 1.75), (0.35, Y_N, 7.4)),
    # low on the steps looking up at the throne and the banner
    "CAM_Throne_35": (35, (0.9, PLAT_Y0 - 0.6, PLAT_Z + 0.35), (0.0, THRONE_Y, PLAT_Z + 3.1)),
    # over (behind/above) the throne looking down the steps at the kneel mark
    "CAM_Kneel_50": (50, (-1.75, THRONE_Y + 1.7, PLAT_Z + DAIS_H + 4.5), (KNEEL[0], KNEEL[1], 0.8)),
    # strict profile two-shot of the kneel mark from the east aisle, long lens through the last arcade bay
    # (column + great pier as dark foreground frames): the kneeler and the figure standing over him, the
    # west brazier glowing behind them, the foot of the steps leading off to the throne (frame right)
    "CAM_Side_85": (85, (8.1, KNEEL[1] + 0.05, 1.2), (0.0, KNEEL[1] + 0.6, 1.15)),
    # worm's-eye from the floor between the kneel mark and the steps, up at the throne, banner and arch
    "CAM_Low_21": (21, (1.5, KNEEL[1] + 1.0, 0.5), (0.0, THRONE_Y, PLAT_Z + 5.0)),
    # over the shoulder of the figure at ADRIAN_MARK (the emperor's right hand), down the steps to the
    # kneeler: the dais-to-floor power relation in one frame
    "CAM_OTS_Throne_40": (40, (-2.3, THRONE_Y + 0.15, PLAT_Z + 1.95), (0.25, KNEEL[1], 0.95)),
    # high wide from the gallery level over the doors: the whole nave, guards, runner, shafts
    "CAM_Gallery_24": (24, (-1.6, Y_S + 2.2, 11.2), (0.6, 47.0, 0.6)),
    # reverse: from behind the throne down the length of the hall to the doors (doors opening / pull-out)
    # (the throne's carved crest silhouetted in the foreground)
    "CAM_Reverse_28": (28, (0.45, THRONE_Y + 1.9, PLAT_Z + 4.75), (0.0, Y_S, 0.4)),
}


def build_cameras(Cc):
    return {n: et.camera(n, Cc, lens, loc, look) for n, (lens, loc, look) in CAM_SPECS.items()}


def _dark_ink(ls):
    """Interior: the env ink ramp is tuned for a pale foggy exterior; in this dark hall keep it near black
    (warm up close, cool far) so lines never read lighter than the stone in shadow."""
    st = ls.linestyle
    for cm in st.color_modifiers:
        if cm.name == "EnvInkDepth":
            cols = [(0.004, 0.002, 0.002), (0.002, 0.002, 0.0025), (0.002, 0.002, 0.0025), (0.004, 0.004, 0.005)]
            for e, c in zip(sorted(cm.color_ramp.elements, key=lambda e: e.position), cols):
                e.color = (*c, 1)
            cm.range_max = 60.0


def setup_eevee(sc):
    ee = sc.eevee
    for attr, v in (("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("use_shadows", True),
                    ("use_gtao", True), ("use_volumetric_shadows", False), ("shadow_resolution_scale", 1.0)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, v)
            except Exception:
                pass
    ro = getattr(ee, "ray_tracing_options", None)
    if ro is not None:
        for attr, v in (("resolution_scale", "2"), ("use_denoise", True), ("screen_trace_quality", 0.25)):
            if hasattr(ro, attr):
                try:
                    setattr(ro, attr, v)
                except Exception:
                    pass


def build(sc=None, proxies=True, atmos=True):
    """Build the throne room into scene `sc`. Returns dict(cams=..., marks=..., doors=..., lights=...)."""
    sc = sc or bpy.context.scene
    root = et.collection("THRONE", sc.collection)
    C = et.collection("THRONE_Architecture", root)
    Ca = et.collection("THRONE_Atmos", root)
    Cl = et.collection("THRONE_Lights", root)
    Cc = et.collection("THRONE_Cams", root)
    Cm = et.collection("THRONE_Marks", root)
    Cp = et.collection("THRONE_Proxies", root)
    M = _mats()
    build_world(sc)
    wins, floor = build_architecture(C, Ca, M)
    doors = build_doors(C, Ca, M)
    build_banner(C, M)
    practicals = build_dressing(C, Ca, Cl, M)
    seat = build_throne(C, M)
    marks = build_marks(Cm, seat)
    if atmos:
        build_shafts(Ca, M, wins)
    if proxies:
        build_proxies(Cp, M, marks)
    lights = tuple(build_lights(Cl)) + tuple(practicals)
    cams = build_cameras(Cc)
    ls = et.ink_exclude_setup(sc, Ca)
    _dark_ink(ls)
    setup_eevee(sc)
    # many shadowed lights + the sun over a 60 m hall overflowed the default 512 MB shadow pool
    # ("Shadow buffer full" on CAM_Reverse_28 -> unshadowed bright patches on the far floor)
    if hasattr(sc.eevee, "shadow_pool_size"):
        sc.eevee.shadow_pool_size = "1024"
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.fps = 24
    sc.camera = cams["CAM_Doors_24"]
    return {"cams": cams, "marks": marks, "doors": doors, "lights": lights}


if __name__ == "__main__":
    build(bpy.context.scene)
