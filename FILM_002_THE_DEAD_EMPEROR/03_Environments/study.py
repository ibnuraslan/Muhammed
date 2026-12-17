"""ENV-02 — The prince's study (Film 002 — The Dead Emperor). Scenes 02 (night: map + markers, fire, Adrian's
cup falls, the fake collapse, Kaelen runs out) and 06 (the same night from Adrian's side: the illness stops, he
goes through the wardrobe into the concealed passage towards the emperor's bedchamber).

build(sc) creates the room procedurally in the studio's painted look (lib/look + lib/style), palette "warm
brown, soft amber, firelight":
  * a stone room, inner 8.4 m x 9.6 m, 4.8 m to a dark timber ceiling (beams on carved corbels), oak wainscot
    to 1.4 m, warm limestone above, oak plank floor
  * west wall: a big stone fireplace (hood, mantel, hearth, andirons, logs, painted lib/fx_fire hearth fire) = the key light
  * north wall: a deep round-headed leaded window (cold moonlight, lattice shadows on the desk and floor,
    a faint moon shaft) between two full-height bookcases; the writing desk under the window
  * centre: the heavy map table on a burgundy rug: painted campaign map, regiment markers (burgundy =
    imperial, black = Varkhazan, a few gold), a three-branch candelabrum, Adrian's cup and a jug
  * east wall: a bookcase, the WARDROBE (two door leaves on hinge empties, a secret back panel on its own hinge
    empty) in front of an opening into the concealed passage (steps down into the dark, ends at
    STUDY_PASSAGE_PORTAL, where corridors.py's service passage connects), a burgundy house banner
  * south wall: the door to the palace corridor (leaf on a hinge empty), an armchair by the fire
  * cameras: CAM_Wide_24, CAM_Reverse_28, CAM_Map_50, CAM_Insert_85, CAM_Low_21, CAM_Passage_24

World layout (metres): +Y = north (window wall), x = 0 the room centre line, floor z = 0, Z up.
Figures' facing in the marks is their local -Y (as in throne_room.py).

Animation (all angles in degrees on rotation_euler.z of the empty; 0 = closed; each empty carries the custom
property "open_deg" with the sign that opens it):
  Wardrobe_Door_Hinge_L (+100) / Wardrobe_Door_Hinge_R (-100) open both leaves into the room
  Wardrobe_Secret_Hinge (-90) swings the back panel into the passage
  Study_Door_Hinge (-90) opens the corridor door into the room
  Cup (empty at the cup's foot): animate it to fall from CUP_MARK to CUP_FLOOR_MARK

Collections: STUDY (all), STUDY_Architecture, STUDY_Props, STUDY_Atmos (flames, glass, shaft: no ink),
STUDY_Lights, STUDY_Cams, STUDY_Marks, STUDY_Proxies.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "lib"))
sys.path.insert(0, _HERE)

from look import toon, flat  # noqa: E402
import env_tools as et  # noqa: E402
from env_tools import Batch, srgb  # noqa: E402
import prop_tools as pt  # noqa: E402
import throne_room as tr  # noqa: E402
import fx_fire  # noqa: E402  (shared house helpers: gloss, shafts, ink, eevee, emblem)

# ----------------------------------------------------------------------------- layout constants
X_W, X_E = -4.2, 4.2          # inner faces of the west / east walls
Y_S, Y_N = 0.0, 9.6           # inner faces of the south / north walls
WALL_T = 0.7
H = 4.8                       # underside of the ceiling planks
WAINS = 1.4                   # wainscot height
# fireplace (west wall)
FP_Y = 5.0
FP_W = 2.6                    # chimney breast width (along y)
FP_D = 0.7                    # breast projection into the room
FP_OW, FP_OH = 1.4, 1.25      # fire opening
# window (north wall)
WIN_X = 0.0
WIN_W = 1.3
WIN_Z = (1.15, 3.05)          # sill .. springing of the round head (top = 3.7)
# wardrobe + secret passage (east wall)
WR_Y = 5.5
WR_W, WR_D, WR_H = 1.7, 0.72, 2.55
PASS_W, PASS_H = 0.92, 2.15   # opening in the east wall behind the wardrobe
PASS_X1 = 8.2                 # end of the passage stub (portal)
STEP_N, STEP_RISE, STEP_RUN = 4, 0.18, 0.3
PASS_STEP_X = 5.7
PASS_Z = -STEP_N * STEP_RISE  # floor level of the lower passage (-0.72)
# door (south wall)
DOOR_X, DOOR_W, DOOR_H = 2.55, 1.3, 2.6
# furniture
TABLE = (0.0, 4.3)
TABLE_W, TABLE_D, TABLE_H = 2.5, 1.45, 0.92
DESK = (0.0, 8.85)
CUP = (1.02, 3.84)            # on the table, Adrian's corner

# moonlight: cold, from the north-east, fairly low so the window lattice falls across the desk and floor
MOON_EL = 34.0
MOON_DIR = (Vector((-0.28, -1.0, 0.0)).normalized() * math.cos(math.radians(MOON_EL)) +
            Vector((0, 0, -math.sin(math.radians(MOON_EL)))))

PAL = {
    "stone": "#5E4A3B", "stone_sh": "#1C1416",
    "trim": "#7E6A55", "wains": "#4A2F1F", "wood_dk": "#2A1A12", "floor": "#4E3323",
    "beam": "#26170F", "ceil": "#3A2517",
    "rug": "#561C20", "rug_or": "#9A6A30", "rug_dk": "#24100E",
    "parch": "#B99A6A", "gold": "#8F6B34", "iron": "#1C1B1D", "burgundy": "#4E1620",
    "wax": "#D9C6A0", "soot": "#0E0B0A",
}
BOOK_COLS = ["#4E1A1C", "#5A3A22", "#2D2A22", "#6B4B26", "#2B3226", "#3B2418", "#7A5A34"]


# ----------------------------------------------------------------------------- materials
def map_mat(name):
    """Painted campaign map on parchment (UV space): land masses from noise with an ink coastline and
    hatched shore, provincial borders (voronoi cell edges) on land, darker sea, burnt / worn edges."""
    m = toon(name, srgb(PAL["parch"]), srgb("#3A2618"), hi=srgb("#E8D3A6"), rim_amt=0.0, paint=0.2, brush=0.12)
    nt, em, col = et._emission_input(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.75, 1.0, 1.0)      # map is ~1.75:1
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    f = nz.outputs["Fac"]
    land = et._math(nt, "GREATER_THAN", f, 0.49)
    coast = et._math(nt, "LESS_THAN", et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", f, 0.49)), 0.0045)
    shore = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", f, 0.49), et._math(nt, "GREATER_THAN", f, 0.465))
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 3.0
    wob = nt.nodes.new("ShaderNodeVectorMath")
    wob.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Color"], wob.inputs[0])
    wob.inputs[1].default_value = (0.35, 0.35, 0.0)
    nt.links.new(mp.outputs[0], wob.inputs[2])
    nt.links.new(wob.outputs[0], vo.inputs["Vector"])
    border = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", vo.outputs["Distance"], 0.006), land)
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", sp.outputs["X"], 0.5))
    dv = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", sp.outputs["Y"], 0.5))
    edge = et._maprange(nt, et._math(nt, "MAXIMUM", du, dv), 0.4, 0.5, 0.0, 0.75)
    frame = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", et._math(nt, "MAXIMUM", du, dv), 0.455),
                     et._math(nt, "LESS_THAN", et._math(nt, "MAXIMUM", du, dv), 0.462))
    sea = et._mix(nt, "MULTIPLY", col, (0.62, 0.62, 0.6), et._math(nt, "SUBTRACT", 1.0, land))
    sea = et._mix(nt, "MULTIPLY", sea, (0.72, 0.7, 0.66), shore)
    ink = et._math(nt, "MAXIMUM", coast, et._math(nt, "MAXIMUM", border, frame))
    out = et._mix(nt, "MIX", sea, (0.05, 0.03, 0.02), ink)
    out = et._mix(nt, "MULTIPLY", out, (0.35, 0.2, 0.1), edge)
    nt.links.new(out, em.inputs["Color"])
    return m


def damp_stone(name, base="#46443F", shadow="#0A0C10", scale=4.2, floor=False):
    """Old, damp masonry for the concealed passages (shared with corridors.py's service passage), painted in
    the same family as the palace stone (toon + env_tools.masonry), only older, darker and dirtier.
    Walls: roughly coursed rubble / rough ashlar (stones ~25-45 cm wide, ~18-30 cm courses; scale = stones per
    metre-ish) whose courses wander and whose widths vary; low per-stone tone variation, faint softened stone
    edges, thin dark recessed mortar, broad soot / grime mottling, dark seep streaks and a green-brown rising-
    damp band at the foot. Kept low-contrast so the lantern light and its falloff are what reads.
    floor=True: worn flagstones (bigger, flatter, mud in the joints, puddles with a faint wet sheen)."""
    m = toon(name, srgb(base), srgb(shadow), hi=srgb("#6E6558"), rim=(1.0, 0.7, 0.42), rim_amt=0.08, paint=0.28,
             brush=0.05)               # (a stronger brush broke the dim, half-lit walls into squiggles)
    nt, em, col = et._emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    # broad grime / soot mottling + fine pocks (world space, shared by walls and floor)
    gn = nt.nodes.new("ShaderNodeTexNoise")
    gn.inputs["Scale"].default_value = 0.9
    gn.inputs["Detail"].default_value = 5.0
    gn.inputs["Roughness"].default_value = 0.6
    nt.links.new(geo.outputs["Position"], gn.inputs["Vector"])
    pk = nt.nodes.new("ShaderNodeTexNoise")
    pk.inputs["Scale"].default_value = 24.0
    pk.inputs["Detail"].default_value = 1.0
    nt.links.new(geo.outputs["Position"], pk.inputs["Vector"])
    if floor:
        vec = geo.outputs["Position"]
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(vec, mp.inputs["Vector"])
        wn = nt.nodes.new("ShaderNodeTexNoise")
        wn.inputs["Scale"].default_value = 1.3
        wn.inputs["Detail"].default_value = 3.0
        nt.links.new(mp.outputs[0], wn.inputs["Vector"])
        wob = nt.nodes.new("ShaderNodeVectorMath")
        wob.operation = "MULTIPLY_ADD"
        nt.links.new(wn.outputs["Color"], wob.inputs[0])
        wob.inputs[1].default_value = (0.18, 0.18, 0.0)
        nt.links.new(mp.outputs[0], wob.inputs[2])
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Randomness"].default_value = 0.7
        nt.links.new(wob.outputs[0], vo.inputs["Vector"])
        vc = nt.nodes.new("ShaderNodeTexVoronoi")
        vc.inputs["Randomness"].default_value = 0.7
        nt.links.new(wob.outputs[0], vc.inputs["Vector"])
        tone = nt.nodes.new("ShaderNodeValToRGB")
        tone.color_ramp.elements[0].color = (0.8, 0.8, 0.8, 1)
        tone.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1)
        nt.links.new(vc.outputs["Color"], tone.inputs[0])
        out = et._mix(nt, "MULTIPLY", col, tone.outputs["Color"], 1.0)
        joint = et._maprange(nt, vo.outputs["Distance"], 0.015, 0.045, 1.0, 0.0)
        out = et._mix(nt, "MULTIPLY", out, (0.4, 0.36, 0.32), joint)                    # mud in the joints
        hgt_src = vo.outputs["Distance"]
    else:
        vec, z = et._wall_uv(nt)                         # metres: (along wall, up)
        bw, rh = 1.55 / scale, 1.05 / scale              # scale 4.2 -> ~37 cm stones, ~25 cm courses
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(vec, sp.inputs[0])
        u, v = sp.outputs["X"], sp.outputs["Y"]
        # courses wander gently up and down along the wall (1D noise in u: the beds stay parallel-ish)
        cw = nt.nodes.new("ShaderNodeTexNoise")
        cw.noise_dimensions = "1D"
        cw.inputs["Scale"].default_value = 0.7
        cw.inputs["Detail"].default_value = 1.0
        nt.links.new(u, cw.inputs["W"])
        v = et._math(nt, "ADD", v, et._math(nt, "MULTIPLY", et._math(nt, "SUBTRACT", cw.outputs["Fac"], 0.5), 0.12))
        # per course, stones of varying length: stretch u with noise that depends on (u, course) only, so the
        # rising joints stay upright inside a course while widths vary along it and from course to course
        row = et._math(nt, "FLOOR", et._math(nt, "DIVIDE", v, rh))
        rv = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(et._math(nt, "MULTIPLY", u, 1.6), rv.inputs[0])
        nt.links.new(et._math(nt, "MULTIPLY", row, 3.17), rv.inputs[1])
        wn = nt.nodes.new("ShaderNodeTexNoise")
        wn.inputs["Scale"].default_value = 1.0
        wn.inputs["Detail"].default_value = 1.0
        nt.links.new(rv.outputs[0], wn.inputs["Vector"])
        u = et._math(nt, "ADD", u, et._math(nt, "MULTIPLY", et._math(nt, "SUBTRACT", wn.outputs["Fac"], 0.5), 0.55))
        cv = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(u, cv.inputs[0])
        nt.links.new(v, cv.inputs[1])
        jn = nt.nodes.new("ShaderNodeTexNoise")                       # small hand-drawn jitter on the joints
        jn.inputs["Scale"].default_value = 7.0
        jn.inputs["Detail"].default_value = 2.0
        nt.links.new(vec, jn.inputs["Vector"])
        wob2 = nt.nodes.new("ShaderNodeVectorMath")
        wob2.operation = "MULTIPLY_ADD"
        nt.links.new(jn.outputs["Color"], wob2.inputs[0])
        wob2.inputs[1].default_value = (0.018, 0.012, 0.0)
        nt.links.new(cv.outputs[0], wob2.inputs[2])
        uvw = wob2.outputs[0]

        def brick(mortar, smooth, c1, c2, mcol, width=None, height=None):
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.offset = 0.42
            br.offset_frequency = 1
            br.squash = 0.72                         # every other course a little shorter (rough coursing)
            br.squash_frequency = 3
            br.inputs["Scale"].default_value = 1.0
            br.inputs["Mortar Size"].default_value = mortar
            br.inputs["Mortar Smooth"].default_value = smooth
            br.inputs["Bias"].default_value = 0.0
            br.inputs["Brick Width"].default_value = width or bw
            br.inputs["Row Height"].default_value = height or rh
            br.inputs["Color1"].default_value = (*c1, 1)
            br.inputs["Color2"].default_value = (*c2, 1)
            br.inputs["Mortar"].default_value = (*mcol, 1)
            nt.links.new(uvw, br.inputs["Vector"])
            return br
        # per-stone tone (low contrast, slightly warm / cool) + thin dark recessed mortar
        br = brick(0.012, 0.6, (0.97, 0.95, 0.92), (0.8, 0.8, 0.8), (0.6, 0.58, 0.55))
        out = et._mix(nt, "MULTIPLY", col, br.outputs["Color"], 1.0)
        # rubble, not ashlar: about a third of the stones are two thin slabs packed into one course (an extra
        # bed joint through the middle of that stone)
        rs = brick(0.0, 0.0, (0.0, 0.0, 0.0), (1.0, 1.0, 1.0), (0.0, 0.0, 0.0))
        rsv = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(rs.outputs["Color"], rsv.inputs[0])
        half = brick(0.012, 0.6, (1, 1, 1), (1, 1, 1), (0.6, 0.58, 0.55), width=100.0, height=rh / 2)
        split = et._math(nt, "MULTIPLY", half.outputs["Fac"], et._math(nt, "GREATER_THAN", rsv.outputs["Val"], 0.62))
        out = et._mix(nt, "MULTIPLY", out, (0.62, 0.6, 0.57), split)
        # dressed faces: soft darkening towards each stone's edges (no outline, just a rounded read)
        pl = brick(0.06, 1.0, (1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (0.86, 0.85, 0.84))
        out = et._mix(nt, "MULTIPLY", out, pl.outputs["Color"], 1.0)
        # painterly variation within a stone (broad strokes)
        sv = nt.nodes.new("ShaderNodeTexNoise")
        sv.inputs["Scale"].default_value = 5.0
        sv.inputs["Detail"].default_value = 3.0
        nt.links.new(vec, sv.inputs["Vector"])
        out = et._mix(nt, "MULTIPLY", out, (0.84, 0.83, 0.82), et._maprange(nt, sv.outputs["Fac"], 0.4, 0.65, 0.0, 1.0))
        hgt_src = et._math(nt, "SUBTRACT", 1.0, et._math(nt, "MAXIMUM", br.outputs["Fac"], split))
    # pitted faces (small dark pocks)
    out = et._mix(nt, "MULTIPLY", out, (0.8, 0.8, 0.82), et._maprange(nt, pk.outputs["Fac"], 0.5, 0.78, 0.0, 0.6))
    # grime / soot mottling (big soft blotches)
    out = et._mix(nt, "MULTIPLY", out, (0.58, 0.56, 0.53), et._maprange(nt, gn.outputs["Fac"], 0.42, 0.68, 0.0, 0.8))
    wet = None
    if not floor:
        # seep streaks: noise stretched along z (thin, dark, soft)
        sm = nt.nodes.new("ShaderNodeMapping")
        sm.inputs["Scale"].default_value = (9.0, 9.0, 0.35)
        nt.links.new(geo.outputs["Position"], sm.inputs["Vector"])
        sn = nt.nodes.new("ShaderNodeTexNoise")
        sn.inputs["Scale"].default_value = 3.0
        sn.inputs["Detail"].default_value = 4.0
        nt.links.new(sm.outputs[0], sn.inputs["Vector"])
        wet = et._maprange(nt, sn.outputs["Fac"], 0.55, 0.7, 0.0, 1.0)
        out = et._mix(nt, "MULTIPLY", out, (0.58, 0.6, 0.6), et._math(nt, "MULTIPLY", wet, 0.6))
        # rising damp: green-brown tide line in the lowest ~0.9 m, darkest at the floor
        damp = et._maprange(nt, z, 0.9, 0.0, 0.0, 1.0)
        dn = et._maprange(nt, gn.outputs["Fac"], 0.3, 0.7, 0.7, 1.0)
        out = et._mix(nt, "MULTIPLY", out, (0.56, 0.58, 0.48), et._math(nt, "MULTIPLY", damp, dn))
    else:
        pn = nt.nodes.new("ShaderNodeTexNoise")
        pn.inputs["Scale"].default_value = 0.8
        pn.inputs["Detail"].default_value = 4.0
        nt.links.new(geo.outputs["Position"], pn.inputs["Vector"])
        wet = et._maprange(nt, pn.outputs["Fac"], 0.56, 0.62, 0.0, 1.0)
        out = et._mix(nt, "MULTIPLY", out, (0.5, 0.5, 0.53), wet)
    nt.links.new(out, em.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.18
    bp.inputs["Distance"].default_value = 0.03
    hgt = et._math(nt, "ADD", hgt_src, et._math(nt, "MULTIPLY", pk.outputs["Fac"], 0.05))
    nt.links.new(hgt, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], et._diffuse(m).inputs["Normal"])
    if floor:       # (on the walls any sheen in the seeps printed bright vertical bars of mirrored light)
        tr._gloss(m, amt=0.2, rough=0.2, col=(0.55, 0.52, 0.48), mask=wet)
    return m


def damp_timber(name, axis="Z"):
    """Old propping timber: dark, split, water-stained oak (grain along `axis`, scuffs, rot stains)."""
    m = toon(name, srgb("#3A2C21"), (0.008, 0.006, 0.006), hi=srgb("#9A7650"), rim=(1.0, 0.7, 0.45), rim_amt=0.22,
             paint=0.32, brush=0.12)
    pt.add_grain(m, scale=4.0, axis=axis, dark=0.4, distortion=8.0, stretch=14.0)
    pt.add_scratches(m, scale=18.0, width=0.05, dark=0.45, light=1.25,
                     stretch={"Z": (1.0, 1.0, 4.0), "Y": (1.0, 4.0, 1.0), "X": (4.0, 1.0, 1.0)}[axis], seed=3.0,
                     stains=0.5, stain_col=(0.4, 0.42, 0.36))
    return m


def cobweb_mat(name):
    """Dusty cobweb sheet (UV): fine radial + ring threads from the corner (u = v = 0), fading out; additive-
    grey, blended, no shadow."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    r = et._math(nt, "SQRT", et._math(nt, "ADD", et._math(nt, "MULTIPLY", u, u), et._math(nt, "MULTIPLY", v, v)))
    ang = et._math(nt, "ARCTAN2", v, u)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    radial = et._math(nt, "LESS_THAN", et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(
        nt, "FRACT", et._math(nt, "ADD", et._math(nt, "MULTIPLY", ang, 9.0), et._math(nt, "MULTIPLY", nz.outputs["Fac"], 0.6))), 0.5)), 0.035)
    rings = et._math(nt, "LESS_THAN", et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", et._math(
        nt, "FRACT", et._math(nt, "ADD", et._math(nt, "MULTIPLY", r, 11.0), et._math(nt, "MULTIPLY", nz.outputs["Fac"], 0.8))), 0.5)), 0.05)
    thr = et._math(nt, "MAXIMUM", radial, et._math(nt, "MULTIPLY", rings, 0.8))
    dust = et._maprange(nt, nz.outputs["Fac"], 0.35, 0.7, 0.05, 0.22)          # dusty film between threads
    a = et._math(nt, "MAXIMUM", et._math(nt, "MULTIPLY", thr, 0.6), dust)
    a = et._math(nt, "MULTIPLY", a, et._maprange(nt, r, 1.0, 0.3, 0.0, 1.0))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.5, 0.48, 0.44, 1)
    em.inputs["Strength"].default_value = 0.35
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (0.55, 0.53, 0.5, 1)
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(dif.outputs[0], add.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, mix.inputs[0])
    nt.links.new(trn.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    et._blended(m)
    return m


def web_tri(corner, e1, e2, size):
    """A triangular cobweb card in a corner: from `corner` along the unit vectors e1, e2."""
    c, e1, e2 = Vector(corner), Vector(e1), Vector(e2)
    return (c, c + e1 * size, c + e2 * size)


def web_object(name, coll, mat, tris):
    """One mesh from cobweb triangles [(corner, p1, p2), ...] with corner-anchored UVs."""
    me = bpy.data.meshes.new(name)
    vs, fs, uvs = [], [], []
    for (c, p1, p2) in tris:
        k = len(vs)
        vs += [tuple(c), tuple(p1), tuple(p2)]
        fs.append((k, k + 1, k + 2))
        uvs.append(((0, 0), (1, 0), (0, 1)))
    me.from_pydata(vs, [], fs)
    uvl = me.uv_layers.new()
    for p, u in zip(me.polygons, uvs):
        for k, li in enumerate(p.loop_indices):
            uvl.data[li].uv = u[k]
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.visible_shadow = False
    return o


def rug_mat(name):
    """Burgundy rug (UV space): ochre double border, a dark field band, a central lozenge medallion."""
    base = srgb(PAL["rug"])
    m = toon(name, base, srgb("#1A0708"), hi=srgb("#8A3A34"), rim_amt=0.0, paint=0.3, brush=0.15)
    nt, em, col = et._emission_input(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", u, 0.5))
    dv = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", v, 0.5))
    # border distance in metres-ish (rug 4.2 x 3.0)
    bu = et._math(nt, "MULTIPLY", et._math(nt, "SUBTRACT", 0.5, du), 4.2)
    bv = et._math(nt, "MULTIPLY", et._math(nt, "SUBTRACT", 0.5, dv), 3.0)
    b = et._math(nt, "MINIMUM", bu, bv)
    band1 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", b, 0.08), et._math(nt, "LESS_THAN", b, 0.13))
    band2 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", b, 0.3), et._math(nt, "LESS_THAN", b, 0.33))
    dark = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", b, 0.13), et._math(nt, "LESS_THAN", b, 0.3))
    # medallion: lozenge in the middle
    lz = et._math(nt, "ADD", et._math(nt, "MULTIPLY", du, 4.2 / 1.1), et._math(nt, "MULTIPLY", dv, 3.0 / 0.75))
    med = et._math(nt, "MULTIPLY", et._math(nt, "LESS_THAN", lz, 1.0), et._math(nt, "GREATER_THAN", lz, 0.86))
    medc = et._math(nt, "LESS_THAN", lz, 0.35)
    # small repeating motif in the dark band
    fu = et._math(nt, "FRACT", et._math(nt, "MULTIPLY", u, 18.0))
    mot = et._math(nt, "MULTIPLY", dark, et._math(nt, "LESS_THAN",
                                                   et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", fu, 0.5)), 0.12))
    orn = et._math(nt, "MAXIMUM", et._math(nt, "MAXIMUM", band1, band2), et._math(nt, "MAXIMUM", med, medc))
    orn = et._math(nt, "MAXIMUM", orn, et._math(nt, "MULTIPLY", mot, 0.8))
    k = tuple(c / max(base[i], 1e-3) for i, c in enumerate(srgb(PAL["rug_or"])))
    out = et._mix(nt, "MULTIPLY", col, tuple(a / b for a, b in zip(srgb(PAL["rug_dk"]), base)), dark)
    out = et._mix(nt, "MULTIPLY", out, tuple(min(c, 6.0) for c in k), orn)
    # worn: a faint pale wear patch where people stand
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["UV"], wn.inputs["Vector"])
    out = et._mix(nt, "SCREEN", out, (0.12, 0.08, 0.06), et._maprange(nt, wn.outputs["Fac"], 0.5, 0.75, 0.0, 0.5))
    nt.links.new(out, em.inputs["Color"])
    return m


def _mats():
    M = {}
    sh = srgb(PAL["stone_sh"])
    rim_cool = (0.62, 0.72, 0.95)          # moonlight rim on the stone
    M["stone"] = et.masonry(toon("ST_Stone_Wall", srgb(PAL["stone"]), sh, hi=srgb("#B88E62"), rim=rim_cool,
                                 rim_amt=0.1, paint=0.25),
                            brick_w=0.9, row_h=0.42, mortar=0.012, mortar_col=(0.42, 0.38, 0.36), var=0.16,
                            damp_h=0.01, bump=0.25, streaks=False)
    M["trim"] = et.masonry(toon("ST_Stone_Trim", srgb(PAL["trim"]), sh, hi=srgb("#B99470"), rim=rim_cool,
                                rim_amt=0.12, paint=0.2),
                           brick_w=1.4, row_h=0.6, mortar=0.006, mortar_col=(0.5, 0.46, 0.42), var=0.08,
                           damp_h=0.01, bump=0.1, streaks=False)
    # fireplace surround: darker, warmer, smoke-stained carved stone (streaks = soot runs)
    M["fp_stone"] = et.masonry(toon("ST_Fireplace_Stone", srgb("#5C4A3A"), srgb("#140D0C"), hi=srgb("#B07A50"),
                                    rim=(1.0, 0.62, 0.35), rim_amt=0.25, paint=0.3, brush=0.15),
                               brick_w=0.85, row_h=0.42, mortar=0.006, mortar_col=(0.42, 0.36, 0.32), var=0.22,
                               damp_h=0.01, bump=0.3, streaks=True)
    M["firebox"] = et.masonry(toon("ST_Firebox_Soot", srgb("#1E1310"), srgb(PAL["soot"]), hi=srgb("#4A2214"),
                                   rim_amt=0.0, paint=0.3),
                              brick_w=0.4, row_h=0.18, mortar=0.02, mortar_col=(0.12, 0.08, 0.07), var=0.3,
                              damp_h=0.01, bump=0.2, streaks=False)
    wood_sh = srgb("#120A07")
    M["wains"] = pt.add_grain(et.planks(toon("ST_Wainscot_Oak", srgb(PAL["wains"]), wood_sh, hi=srgb("#B07A4A"),
                                             rim=(1.0, 0.7, 0.45), rim_amt=0.15, paint=0.22),
                                        width=0.55, axis="Y", var=0.1, gap_col=(0.3, 0.22, 0.18), bump=0.15),
                              scale=5.0, dark=0.75)
    M["wood"] = pt.add_grain(toon("ST_Wood_Dark", srgb(PAL["wood_dk"]), (0.008, 0.005, 0.004), hi=srgb("#8A5A36"),
                                  rim=(1.0, 0.72, 0.48), rim_amt=0.22, paint=0.22), scale=6.0, dark=0.7)
    M["wood_mid"] = pt.add_grain(toon("ST_Wood_Oak", srgb(PAL["wains"]), wood_sh, hi=srgb("#B88452"),
                                      rim=(1.0, 0.72, 0.48), rim_amt=0.2, paint=0.22), scale=6.0, dark=0.7)
    M["floor"] = tr._gloss(et.planks(toon("ST_Floor_Oak", srgb(PAL["floor"]), srgb("#0E0806"), hi=srgb("#B4804E"),
                                          rim_amt=0.0, paint=0.15, brush=0.12),
                                     width=0.24, axis="Y", var=0.2, gap_col=(0.2, 0.14, 0.11), bump=0.2),
                           amt=0.1, rough=0.25, col=(1.0, 0.86, 0.7))
    M["beam"] = pt.add_grain(toon("ST_Ceiling_Beam", srgb(PAL["beam"]), (0.006, 0.004, 0.003), hi=srgb("#6A4428"),
                                  rim=(1.0, 0.7, 0.45), rim_amt=0.12, paint=0.25), scale=4.0, dark=0.7)
    M["ceil"] = et.planks(toon("ST_Ceiling_Planks", srgb(PAL["ceil"]), (0.01, 0.006, 0.005), hi=srgb("#7A5030"),
                               rim_amt=0.0, paint=0.25), width=0.2, axis="X", var=0.15, gap_col=(0.15, 0.1, 0.08),
                          bump=0.1)
    M["rug"] = rug_mat("ST_Rug")
    M["map"] = map_mat("ST_Campaign_Map")
    M["parch"] = toon("ST_Parchment", srgb(PAL["parch"]), srgb("#3A2618"), hi=srgb("#EAD6AA"), rim_amt=0.05, paint=0.2)
    gold = toon("ST_Gold", srgb(PAL["gold"]), (0.05, 0.03, 0.015), hi=(0.9, 0.68, 0.32), rim=(1.0, 0.82, 0.5),
                rim_amt=0.35, paint=0.12)
    M["gold"] = pt.add_spec(gold, color=(1.0, 0.86, 0.55), rough=0.2, lo=0.2, hi=0.35)
    M["iron"] = pt.add_spec(toon("ST_Iron_Black", srgb(PAL["iron"]), (0.006, 0.006, 0.008), hi=(0.32, 0.3, 0.3),
                                 rim=(1.0, 0.75, 0.5), rim_amt=0.3, paint=0.12), rough=0.3, lo=0.25, hi=0.4,
                            color=(0.8, 0.74, 0.7))
    M["pewter"] = pt.add_spec(toon("ST_Pewter", srgb("#5E5A55"), (0.03, 0.03, 0.035), hi=(0.75, 0.72, 0.68),
                                   rim=(1.0, 0.8, 0.6), rim_amt=0.35, paint=0.1), rough=0.18, lo=0.2, hi=0.35)
    M["wax"] = toon("ST_Candle_Wax", srgb(PAL["wax"]), srgb("#6A4A30"), hi=(1.0, 0.92, 0.75), rim=(1.0, 0.8, 0.5),
                    rim_amt=0.3, paint=0.1)
    bur = srgb(PAL["burgundy"])
    red = toon("ST_Banner_Burgundy", bur, (0.03, 0.006, 0.012), hi=(0.42, 0.1, 0.1), rim=(1.0, 0.5, 0.4),
               rim_amt=0.2, paint=0.3)
    M["banner"] = tr.gold_trim(red, lambda nt: tr.emblem_mask(nt), srgb(PAL["gold"]), bur)
    M["cushion"] = toon("ST_Cushion_Burgundy", bur, (0.03, 0.006, 0.012), hi=(0.4, 0.1, 0.1), rim_amt=0.15, paint=0.3)
    M["leather"] = toon("ST_Leather", srgb("#3B2116"), (0.015, 0.008, 0.006), hi=srgb("#8A5434"),
                        rim=(1.0, 0.7, 0.45), rim_amt=0.25, paint=0.25)
    M["robe"] = toon("ST_Robe_Cloth", srgb("#2A2630"), (0.01, 0.008, 0.012), rim=(0.8, 0.85, 1.0), rim_amt=0.2,
                     paint=0.3)
    M["robe2"] = toon("ST_Robe_Burgundy", srgb("#3E1218"), (0.02, 0.005, 0.008), rim_amt=0.2, paint=0.3)
    M["books"] = [toon(f"ST_Book_{i}", srgb(c), tuple(x * 0.12 for x in srgb(c)), rim=(1.0, 0.75, 0.5),
                       rim_amt=0.18, paint=0.3) for i, c in enumerate(BOOK_COLS)]
    M["pages"] = toon("ST_Book_Pages", srgb("#A88C62"), srgb("#2E2016"), rim_amt=0.05, paint=0.2)
    M["marker_imp"] = pt.add_spec(toon("ST_Marker_Burgundy", srgb("#6A1C24"), (0.03, 0.005, 0.01),
                                       hi=(0.6, 0.2, 0.2), rim_amt=0.3, paint=0.1), rough=0.2, lo=0.2, hi=0.35)
    M["marker_enemy"] = pt.add_spec(toon("ST_Marker_Black", srgb("#1A1A1C"), (0.004, 0.004, 0.005),
                                         hi=(0.4, 0.38, 0.36), rim_amt=0.3, paint=0.1), rough=0.2, lo=0.2, hi=0.35)
    # emissive / atmos
    M["glass"] = flat("ST_Window_Moon", (0.42, 0.55, 0.85), 1.6)
    M["sky"] = flat("ST_Night_Sky", (0.06, 0.09, 0.18), 1.0)
    M["shaft"] = tr.shaft_mat("ST_Moon_Shaft", (0.5, 0.62, 0.95), 0.045)
    M["dark"] = flat("ST_Void", (0.004, 0.003, 0.003))
    # same damp stone as corridors.py's service passage (the two join seamlessly)
    M["passage"] = damp_stone("ST_Passage_Stone")
    M["passage_floor"] = damp_stone("ST_Passage_Flags", base="#4E4D49", scale=1.5, floor=True)
    M["passage_wood"] = damp_timber("ST_Passage_Timber", "Z")
    M["passage_wood_h"] = damp_timber("ST_Passage_Timber_Beam", "Y")
    M["cobweb"] = cobweb_mat("ST_Cobweb")
    M["proxy"] = toon("ST_Proxy_Standin", srgb("#5E6B78"), (0.05, 0.06, 0.08), rim=(0.9, 0.9, 1.0), rim_amt=0.3,
                      paint=0.1)
    M["proxy_hero"] = toon("ST_Proxy_Kaelen", srgb("#5A2A30"), (0.04, 0.01, 0.015), rim=(0.9, 0.9, 1.0),
                           rim_amt=0.4, paint=0.1)
    return M


# ----------------------------------------------------------------------------- helpers
def _wall_holes(b, axis, plane, t, span, z_top, holes):
    """Solid wall slab along one axis with rectangular holes. axis 'x': wall runs along x at y = plane (centre),
    thickness t; axis 'y': runs along y at x = plane. span=(a0, a1) along the run, z 0..z_top.
    holes: list of (a0, a1, z0, z1)."""
    def box(a0, a1, z0, z1):
        if a1 - a0 < 1e-3 or z1 - z0 < 1e-3:
            return
        c = (a0 + a1) / 2
        if axis == "x":
            b.box((c, plane, (z0 + z1) / 2), (a1 - a0, t, z1 - z0))
        else:
            b.box((plane, c, (z0 + z1) / 2), (t, a1 - a0, z1 - z0))
    cur = span[0]
    for a0, a1, z0, z1 in sorted(holes):
        box(cur, a0, 0, z_top)
        box(a0, a1, 0, z0)
        box(a0, a1, z1, z_top)
        cur = a1
    box(cur, span[1], 0, z_top)


def _round_head(b, axis, plane, t, c, w, z_spring, n=7):
    """Infill the upper corners of a rectangular hole (width w centred at c, top at z_spring + w/2) so the
    opening reads with a round head."""
    r = w / 2
    for s in (-1, 1):
        for k in range(n):
            a_lo = math.pi / 2 * k / n
            a_hi = math.pi / 2 * (k + 1) / n
            u0, u1 = r * math.cos(a_hi), r * math.cos(a_lo)
            zz = z_spring + r * math.sin(a_hi)
            hh = (z_spring + r) - zz + 0.02
            if hh > 0.005:
                if axis == "x":
                    b.box((c + s * (u0 + u1) / 2, plane, zz + hh / 2), (u1 - u0 + 0.01, t, hh))
                else:
                    b.box((plane, c + s * (u0 + u1) / 2, zz + hh / 2), (t, u1 - u0 + 0.01, hh))


class Frame:
    """Local placement frame for furniture against a wall: u along the wall, d out of the wall, z up."""

    def __init__(self, origin, facing):
        self.o = Vector(origin)
        self.facing = facing                          # direction the front looks: '-y', '+y', '-x', '+x'
        self.rz = {"-y": 0.0, "+x": 90.0, "+y": 180.0, "-x": -90.0}[facing]
        self.R = Matrix.Rotation(math.radians(self.rz), 3, "Z")

    def p(self, u, d, z):
        # local: +x = u, -y = d (front), z
        return tuple(self.o + self.R @ Vector((u, -d, z)))

    def box(self, b, u, d, z, su, sd, sz, bevel=0.0, rot=(0, 0, 0)):
        b.box(self.p(u, d, z), (su, sd, sz), rot=(rot[0], rot[1], rot[2] + self.rz), bevel=bevel)


def _capsule(b, x, y, z0, h, r, seg=12):
    tr._capsule(b, x, y, z0, h, r, seg)


# ----------------------------------------------------------------------------- architecture
def build_architecture(C, Ca, M):
    st, trim, wain, fbx, dark = Batch(), Batch(), Batch(), Batch(), Batch()
    zt = H + 0.6
    # ---- walls (centre planes WALL_T/2 outside the inner faces)
    ys = Y_S - WALL_T / 2
    yn = Y_N + WALL_T / 2
    xw = X_W - WALL_T / 2
    xe = X_E - WALL_T / 2 - 0.0
    span_x = (X_W - WALL_T, X_E + WALL_T)
    # south: door hole
    _wall_holes(st, "x", ys, WALL_T, span_x, zt, [(DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2, 0, DOOR_H)])
    # north: window hole (rect to the top of the round head)
    _wall_holes(st, "x", yn, WALL_T, span_x, zt, [(WIN_X - WIN_W / 2, WIN_X + WIN_W / 2, WIN_Z[0], WIN_Z[1] + WIN_W / 2)])
    _round_head(st, "x", yn, WALL_T, WIN_X, WIN_W, WIN_Z[1], n=14)
    # west: solid (the fireplace breast is built in front of it; the firebox is recessed into it)
    _wall_holes(st, "y", xw, WALL_T, (Y_S, Y_N), zt, [(FP_Y - FP_OW / 2, FP_Y + FP_OW / 2, 0, FP_OH)])
    # east: the passage opening behind the wardrobe (a thicker wall here: 0.6 m + passage walls)
    xe = X_E + WALL_T / 2
    _wall_holes(st, "y", xe, WALL_T, (Y_S, Y_N), zt, [(WR_Y - PASS_W / 2, WR_Y + PASS_W / 2, 0, PASS_H)])

    # ---- window reveal: sill, splayed jamb trim, leaded lattice, glass + night sky
    yw0, yw1 = Y_N, Y_N + WALL_T
    trim.box((WIN_X, Y_N + 0.12, WIN_Z[0] - 0.05), (WIN_W + 0.5, 0.36, 0.1), bevel=0.02)       # inner sill
    for s in (-1, 1):
        trim.box((WIN_X + s * (WIN_W / 2 + 0.11), Y_N + 0.02, (WIN_Z[0] + WIN_Z[1]) / 2),
                 (0.22, 0.08, WIN_Z[1] - WIN_Z[0]), bevel=0.015)
    tr.sweep_ring(trim, "x", (WIN_X, Y_N + 0.02), WIN_W / 2, 0.22, 0.08, WIN_Z[1], seg=18)
    lat = Batch()
    yl = Y_N + WALL_T * 0.55
    zc = (WIN_Z[0] + WIN_Z[1] + WIN_W / 2) / 2
    hgt = WIN_Z[1] + WIN_W / 2 - WIN_Z[0]
    for k in range(-9, 10):
        for sgn in (-1, 1):
            # diamond lattice: long bars at +-55 deg, clipped by the masonry around the hole
            lat.box((WIN_X + k * 0.2, yl, zc), (0.016, 0.02, hgt * 1.9), rot=(0, sgn * 33, 0))
    lat.box((WIN_X, yl, zc), (0.05, 0.05, hgt + 0.2))                                    # central mullion
    for z in (WIN_Z[0] + 0.75, WIN_Z[0] + 1.5):
        lat.box((WIN_X, yl, z), (WIN_W + 0.2, 0.05, 0.05))                              # transoms (saddle bars)
    lat.finish("Window_Lattice", M["iron"], C)
    gl = Batch()
    gl.box((WIN_X, Y_N + WALL_T * 0.6, zc), (WIN_W + 0.1, 0.01, hgt + 0.1))
    g = gl.finish("Window_Glass", M["glass"], Ca)
    g.visible_shadow = False
    # dim night sky behind (for reverse angles), off for shadows
    sk = et.uv_plane("Night_Sky", Ca, M["sky"], (0, Y_N + 6.0, 3.0), (20, 10), rot=(90, 0, 0))
    sk.visible_shadow = False

    # ---- wainscot (oak panels with a moulded cap rail and skirting), all four walls (gaps for openings)
    def wains_run(axis, plane, face_sign, a0, a1, cuts):
        segs = []
        cur = a0
        for c0, c1 in sorted(cuts):
            segs.append((cur, c0))
            cur = c1
        segs.append((cur, a1))
        for s0, s1 in segs:
            if s1 - s0 < 0.05:
                continue
            c = (s0 + s1) / 2
            L = s1 - s0
            off = plane + face_sign * 0.03
            if axis == "x":
                wain.box((c, off, WAINS / 2), (L, 0.06, WAINS))
                trim_box = ((c, plane + face_sign * 0.075, WAINS + 0.03), (L, 0.1, 0.07))
                sk_box = ((c, plane + face_sign * 0.05, 0.09), (L, 0.06, 0.18))
                # raised panels
                n = max(1, round(L / 0.9))
                for i in range(n):
                    pc = s0 + (i + 0.5) * L / n
                    wain.box((pc, plane + face_sign * 0.065, WAINS * 0.52), (L / n - 0.16, 0.03, WAINS * 0.62),
                             bevel=0.012)
            else:
                wain.box((off, c, WAINS / 2), (0.06, L, WAINS))
                trim_box = ((plane + face_sign * 0.075, c, WAINS + 0.03), (0.1, L, 0.07))
                sk_box = ((plane + face_sign * 0.05, c, 0.09), (0.06, L, 0.18))
                n = max(1, round(L / 0.9))
                for i in range(n):
                    pc = s0 + (i + 0.5) * L / n
                    wain.box((plane + face_sign * 0.065, pc, WAINS * 0.52), (0.03, L / n - 0.16, WAINS * 0.62),
                             bevel=0.012)
            wain.box(*trim_box, bevel=0.02)
            wain.box(*sk_box)

    wains_run("x", Y_S, 1, X_W, X_E, [(DOOR_X - DOOR_W / 2 - 0.2, DOOR_X + DOOR_W / 2 + 0.2)])
    wains_run("x", Y_N, -1, X_W, X_E, [(-4.3, -1.05), (1.05, 4.3)])          # mostly hidden by bookcases
    wains_run("y", X_W, 1, Y_S, Y_N, [(FP_Y - FP_W / 2, FP_Y + FP_W / 2)])
    wains_run("y", X_E, -1, Y_S, Y_N, [(1.3, 4.0), (WR_Y - WR_W / 2 - 0.05, WR_Y + WR_W / 2 + 0.05)])
    # stone cornice under the ceiling
    for axis, plane, sgn in (("x", Y_S, 1), ("x", Y_N, -1), ("y", X_W, 1), ("y", X_E, -1)):
        if axis == "x":
            trim.box((0, plane + sgn * 0.09, H - 0.12), (X_E - X_W, 0.18, 0.24), bevel=0.03)
        else:
            trim.box((plane + sgn * 0.09, (Y_S + Y_N) / 2, H - 0.12), (0.18, Y_N - Y_S, 0.24), bevel=0.03)

    # ---- door frame (south): stone jambs + lintel
    for s in (-1, 1):
        trim.box((DOOR_X + s * (DOOR_W / 2 + 0.14), Y_S + 0.04, DOOR_H / 2 + 0.05), (0.28, 0.14, DOOR_H + 0.1),
                 bevel=0.02)
    trim.box((DOOR_X, Y_S + 0.05, DOOR_H + 0.2), (DOOR_W + 0.7, 0.18, 0.32), bevel=0.03)
    # dark corridor beyond the door (seen when open)
    dark.box((DOOR_X, Y_S - WALL_T - 1.5, 1.5), (3.0, 0.1, 3.0))

    # ---- fireplace: breast, opening frame, mantel, hood, hearth, firebox
    x_f = X_W + FP_D
    y0, y1 = FP_Y - FP_W / 2, FP_Y + FP_W / 2
    o0, o1 = FP_Y - FP_OW / 2, FP_Y + FP_OW / 2
    st.box(((X_W + x_f) / 2, (y0 + o0) / 2, H / 2), (FP_D, o0 - y0, H))
    st.box(((X_W + x_f) / 2, (o1 + y1) / 2, H / 2), (FP_D, y1 - o1, H))
    st.box(((X_W + x_f) / 2, FP_Y, (FP_OH + H) / 2), (FP_D, FP_OW, H - FP_OH))
    # jamb pilasters + lintel beam + mantel shelf (projecting) + corbels: carved, smoke-darkened stone (own
    # material), built up in stepped layers so it reads as a moulded surround, not one pale flat slab
    fp = Batch()
    for s in (-1, 1):
        yj = FP_Y + s * (FP_OW / 2 + 0.16)
        fp.box((x_f + 0.07, yj, FP_OH / 2), (0.16, 0.32, FP_OH), bevel=0.02)                    # jamb
        fp.box((x_f + 0.16, yj + s * 0.03, FP_OH / 2 - 0.05), (0.04, 0.16, FP_OH - 0.38), bevel=0.01)  # sunk face strip
        fp.box((x_f + 0.1, yj, 0.09), (0.24, 0.38, 0.18), bevel=0.02)                          # plinth block
        fp.box((x_f + 0.1, FP_Y + s * (FP_OW / 2 + 0.015), FP_OH / 2), (0.06, 0.04, FP_OH), bevel=0.008)  # inner roll
        # carved console: three stepped blocks swelling out under the mantel
        for k, (dz, dx, h) in enumerate(((0.0, 0.18, 0.1), (0.1, 0.24, 0.1), (0.2, 0.3, 0.12))):
            fp.box((x_f + dx / 2 + 0.02, yj, FP_OH + dz + h / 2 - 0.02), (dx, 0.3 + k * 0.03, h), bevel=0.02)
    fp.box((x_f + 0.07, FP_Y, FP_OH + 0.2), (0.16, FP_OW + 0.7, 0.4), bevel=0.02)            # lintel
    fp.box((x_f + 0.12, FP_Y, FP_OH + 0.04), (0.06, FP_OW + 0.04, 0.06), bevel=0.01)          # lintel soffit roll
    fp.box((x_f + 0.165, FP_Y, FP_OH + 0.21), (0.03, FP_OW - 0.1, 0.22), bevel=0.008)        # frieze panel (raised)
    fp.box((x_f + 0.19, FP_Y, FP_OH + 0.21), (0.03, 0.26, 0.26), rot=(45, 0, 0), bevel=0.008)  # centre lozenge
    fp.box((x_f + 0.12, FP_Y, FP_OH + 0.385), (0.26, FP_W, 0.05), bevel=0.015)              # bed moulding
    fp.box((x_f + 0.17, FP_Y, FP_OH + 0.46), (0.36, FP_W + 0.2, 0.1), bevel=0.02)            # mantel shelf
    fp.box((x_f + 0.04, FP_Y, FP_OH + 0.56), (0.12, FP_W - 0.1, 0.1), bevel=0.02)
    fp.finish("Fireplace_Surround", M["fp_stone"], C)
    # hood: stepped string course and a plain tapering stack to the cornice
    trim.box((x_f + 0.03, FP_Y, 3.2), (0.1, FP_W, 0.14), bevel=0.02)
    # overmantel panel (dark wood) with a small gold device
    wain.box((x_f + 0.03, FP_Y, 2.45), (0.05, 1.5, 0.95), bevel=0.02)
    # hearth slab + firebox (recessed into the west wall)
    trim.box((x_f + 0.35, FP_Y, 0.04), (0.7, FP_W + 0.1, 0.08), bevel=0.015)
    xb = X_W - 0.5
    fbx.box(((xb + x_f) / 2 - 0.02, FP_Y, 0.02), (x_f - xb, FP_OW, 0.04))                    # floor
    fbx.box((xb - 0.05, FP_Y, FP_OH / 2), (0.1, FP_OW, FP_OH + 0.1))                            # back
    for s in (-1, 1):                                                                           # splayed cheeks
        fbx.box(((xb + x_f) / 2, FP_Y + s * (FP_OW / 2 - 0.05), FP_OH / 2), (x_f - xb + 0.05, 0.1, FP_OH),
                rot=(0, 0, s * 8))
    fbx.box(((xb + x_f) / 2, FP_Y, FP_OH + 0.05), (x_f - xb, FP_OW, 0.1))

    # ---- ceiling: planks + heavy beams across x on stone corbels
    cl = Batch()
    cl.box((0, (Y_S + Y_N) / 2, H + 0.06), (X_E - X_W + 0.2, Y_N - Y_S + 0.2, 0.12))
    bm = Batch()
    for y in [0.9 + i * 1.6 for i in range(6)]:
        bm.box((0, y, H - 0.17), (X_E - X_W, 0.3, 0.34), bevel=0.02)
        for s in (-1, 1):
            trim.box((s * (X_E - 0.18), y, H - 0.42), (0.36, 0.38, 0.2), bevel=0.03)
            trim.box((s * (X_E - 0.12), y, H - 0.58), (0.24, 0.32, 0.14), bevel=0.02)
    for x in (-2.1, 0.0, 2.1):                     # light purlins between the beams
        bm.box((x, (Y_S + Y_N) / 2, H - 0.05), (0.16, Y_N - Y_S, 0.1))

    # ---- floor
    fl = Batch()
    fl.box((0, (Y_S + Y_N) / 2, -0.1), (X_E - X_W + 1.4, Y_N - Y_S + 1.4, 0.2))
    fl.finish("Floor_Oak", M["floor"], C)

    st.finish("Walls", M["stone"], C)
    trim.finish("Stone_Trim", M["trim"], C)
    wain.finish("Wainscot", M["wains"], C)
    fbx.finish("Firebox", M["firebox"], C)
    cl.finish("Ceiling_Planks", M["ceil"], C)
    bm.finish("Ceiling_Beams", M["beam"], C)
    dark.finish("Doorway_Dark", M["dark"], C)


def passage_dressing(C, Ca, M, rnd, x_range, y0, y1, floor_z, ceil_z, posts, beam_axis, tag, skip=()):
    """Shared dressing for the old hidden passages (study stub + corridors service passage): rough projecting
    stones on both walls, rubble, grit and a broken lath on the floor, cobwebs in the corners of every timber
    frame and along the ceiling, iron spikes. The passage runs along y (x_range = wall faces), floor/ceil
    are functions of y. posts = y stations of the timber frames. skip = y ranges kept clear (doors).
    beam_axis: grain axis of the lintels."""
    xa, xb = x_range
    st, rb, wd = Batch(), Batch(), Batch()
    tris = []
    clear = lambda y: all(not (a - 0.35 <= y <= b + 0.35) for a, b in skip)
    n = int(abs(y1 - y0) * 1.3)
    for _ in range(n):
        y = rnd.uniform(y0 + 0.3, y1 - 0.3)
        if not clear(y):
            continue
        side = rnd.choice((-1, 1))
        fz, cz = floor_z(y), ceil_z(y)
        z = rnd.uniform(fz + 0.15, cz - 0.25)
        x = (xa + 0.025) if side < 0 else (xb - 0.025)
        st.box((x, y, z), (rnd.uniform(0.05, 0.11), rnd.uniform(0.22, 0.5), rnd.uniform(0.14, 0.28)),
               rot=(rnd.uniform(-5, 5), rnd.uniform(-4, 4), rnd.uniform(-4, 4)), bevel=0.025)
    # floor: rubble against the walls, grit in the middle, a few fallen lath / splinters
    for _ in range(int(abs(y1 - y0) * 5)):
        y = rnd.uniform(y0 + 0.2, y1 - 0.2)
        if not clear(y):
            continue
        edge = rnd.random() < 0.75
        x = (xa + rnd.uniform(0.04, 0.16)) if rnd.random() < 0.5 else (xb - rnd.uniform(0.04, 0.16))
        if not edge:
            x = rnd.uniform(xa + 0.15, xb - 0.15)
        r = rnd.uniform(0.02, 0.07) if edge else rnd.uniform(0.008, 0.02)
        rb.sphere((x, y, floor_z(y) + r * 0.45), r, scale=(rnd.uniform(0.8, 1.4), rnd.uniform(0.8, 1.4), 0.6),
                  seg=6, rings=4)
    for _ in range(max(2, int(abs(y1 - y0) / 4))):
        y = rnd.uniform(y0 + 0.5, y1 - 0.5)
        if not clear(y):
            continue
        wd.box((rnd.uniform(xa + 0.2, xb - 0.2), y, floor_z(y) + 0.012), (0.04, rnd.uniform(0.35, 0.8), 0.02),
               rot=(0, rnd.uniform(-6, 6), rnd.uniform(-40, 40)))
    # cobwebs: in the upper corners of every frame (between post, lintel and wall) + a few along the ceiling
    for y in posts:
        if not clear(y):
            continue
        cz = ceil_z(y)
        for side in (-1, 1):
            if rnd.random() < 0.3:
                continue
            x = (xa + 0.14) if side < 0 else (xb - 0.14)
            for dy in (-1, 1):
                if rnd.random() < 0.45:
                    tris.append(web_tri((x, y + dy * 0.08, cz - 0.2), (0, dy * 0.7, 0.7 * 0.0 + 0.0),
                                        (-side * 0.6, 0, 0.0), rnd.uniform(0.25, 0.45)))
                    c = Vector((x, y + dy * 0.08, cz - 0.2))
                    tris[-1] = (c, c + Vector((0, dy, 0)) * rnd.uniform(0.25, 0.4),
                                c + Vector((-side * 0.25, dy * 0.15, -0.3)).normalized() * rnd.uniform(0.25, 0.4))
    for _ in range(int(abs(y1 - y0) / 1.6)):
        y = rnd.uniform(y0 + 0.4, y1 - 0.4)
        if not clear(y):
            continue
        side = rnd.choice((-1, 1))
        x = xa if side < 0 else xb
        c = Vector((x + -side * 0.01, y, ceil_z(y) - 0.01))
        tris.append((c, c + Vector((0, rnd.choice((-1, 1)), 0)) * rnd.uniform(0.3, 0.6),
                     c + Vector((-side * 0.6, 0, -0.45)).normalized() * rnd.uniform(0.2, 0.4)))
    st.finish(f"{tag}_Stones_Proud", M["passage"], C)
    rb.finish(f"{tag}_Rubble", M["passage_floor"], C)
    wd.finish(f"{tag}_Debris_Wood", M["passage_wood_h"], C)
    if tris:
        web_object(f"{tag}_Cobwebs", Ca, M["cobweb"], tris)


def build_passage(C, M, Ca=None):
    """The concealed passage behind the wardrobe: through the east wall, four steps down, then straight on
    into the dark to STUDY_PASSAGE_PORTAL (x = PASS_X1). Old damp rubble stone, worn flags, sagging timber
    props, cobwebs and debris (see passage_dressing / damp_stone)."""
    ps, fl, wd, wh = Batch(), Batch(), Batch(), Batch()
    x0 = X_E + WALL_T
    y0, y1 = WR_Y - PASS_W / 2, WR_Y + PASS_W / 2
    t = 0.4
    for s, yy in ((-1, y0), (1, y1)):
        ps.box(((x0 + PASS_X1) / 2, yy + s * t / 2, (PASS_Z + PASS_H + 0.4) / 2 - 0.1),
               (PASS_X1 - x0 + 0.02, t, PASS_H - PASS_Z + 0.6))
    # floor: upper landing then steps then the lower run
    fl.box(((X_E + PASS_STEP_X) / 2, WR_Y, -0.1), (PASS_STEP_X - X_E, PASS_W, 0.2))
    for i in range(STEP_N):
        xs = PASS_STEP_X + i * STEP_RUN
        top = -(i + 1) * STEP_RISE
        fl.box(((xs + PASS_X1) / 2, WR_Y, top - 0.1), (PASS_X1 - xs, PASS_W, 0.2), bevel=0.02)
    # ceiling: steps down with the floor
    ps.box(((x0 + PASS_STEP_X + 0.6) / 2, WR_Y, PASS_H + 0.15), (PASS_STEP_X + 0.6 - x0, PASS_W + 0.1, 0.3))
    ps.box(((PASS_STEP_X + 0.6 + PASS_X1) / 2, WR_Y, PASS_Z + PASS_H + 0.15),
           (PASS_X1 - PASS_STEP_X - 0.6, PASS_W + 0.1, 0.3))
    ps.box((PASS_STEP_X + 0.6, WR_Y, PASS_Z / 2 + PASS_H + 0.15), (0.3, PASS_W + 0.1, -PASS_Z + 0.3))
    # timber props: lintel on two posts, a packing wedge, slightly out of true (old work)
    rnd = random.Random(5)
    posts = (5.3, 6.6, 7.7)
    for x in posts:
        zf = 0.0 if x < PASS_STEP_X else PASS_Z
        zc = PASS_H if x < PASS_STEP_X + 0.6 else PASS_Z + PASS_H
        wh.box((x, WR_Y, zc - 0.08), (0.18, PASS_W + 0.05, 0.16), bevel=0.015, rot=(rnd.uniform(-2, 2), 0, 0))
        wh.box((x, WR_Y + 0.2, zc - 0.17), (0.15, 0.22, 0.03), rot=(4, 0, 0))                 # wedge
        for s in (-1, 1):
            wd.box((x, WR_Y + s * (PASS_W / 2 - 0.06), (zf + zc) / 2), (0.14, 0.12, zc - zf), bevel=0.015,
                   rot=(rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), 0))
    ps.finish("Passage_Stone", M["passage"], C)
    fl.finish("Passage_Floor", M["passage_floor"], C)
    wd.finish("Passage_Timber", M["passage_wood"], C)
    wh.finish("Passage_Timber_Beams", M["passage_wood_h"], C)
    # rotate the shared (y-running) dressing into this x-running passage via a parent empty
    if Ca is not None:
        piv = bpy.data.objects.new("Passage_Dressing_Pivot", None)
        C.objects.link(piv)
        piv.matrix_world = Matrix.Translation((0, WR_Y, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z")
        before = set(bpy.data.objects)
        floor_z = lambda y: 0.0 if y < PASS_STEP_X else PASS_Z
        ceil_z = lambda y: PASS_H if y < PASS_STEP_X + 0.6 else PASS_Z + PASS_H
        passage_dressing(C, Ca, M, random.Random(9), (-PASS_W / 2, PASS_W / 2), x0 + 0.1, PASS_X1 - 0.1,
                         floor_z, ceil_z, posts, "Y", "Passage", skip=((PASS_STEP_X - 0.1, PASS_STEP_X + STEP_N * STEP_RUN),))
        for o in set(bpy.data.objects) - before:
            o.parent = piv
    # far end: darkness (the passage continues in corridors.py)
    d = Batch()
    d.box((PASS_X1 + 1.5, WR_Y, PASS_Z + 1.0), (0.1, PASS_W + 0.5, 3))
    d.finish("Passage_Dark_End", M["dark"], C)


def build_wardrobe(C, M):
    """Tall dark wardrobe against the east wall, front faces -x. Doors and the secret back panel are separate
    objects parented to hinge empties. Inside: a hanging rail with two robes pushed to the sides."""
    xf = X_E - WR_D                           # front face
    xb = X_E - 0.02
    yc = WR_Y
    hw = WR_W / 2
    w, ir, gd = Batch(), Batch(), Batch()
    # carcass: sides, top + cornice, plinth, base, fixed back strips around the secret panel
    for s in (-1, 1):
        w.box(((xf + xb) / 2, yc + s * (hw - 0.03), WR_H / 2), (xb - xf, 0.06, WR_H), bevel=0.01)
    w.box(((xf + xb) / 2, yc, WR_H - 0.03), (xb - xf, WR_W, 0.06))
    w.box(((xf + xb) / 2 - 0.03, yc, WR_H + 0.06), (xb - xf + 0.1, WR_W + 0.12, 0.12), bevel=0.02)       # cornice
    w.box(((xf + xb) / 2 - 0.05, yc, WR_H + 0.16), (xb - xf + 0.14, WR_W + 0.2, 0.08), bevel=0.02)
    w.box(((xf + xb) / 2, yc, 0.09), (xb - xf + 0.04, WR_W + 0.04, 0.18), bevel=0.015)                  # plinth
    w.box(((xf + xb) / 2, yc, 0.2), (xb - xf, WR_W, 0.04))
    sp_w = PASS_W - 0.02
    for s in (-1, 1):
        a = sp_w / 2
        w.box((xb - 0.015, yc + s * (a + (hw - a) / 2), WR_H / 2), (0.03, hw - a, WR_H))
    w.box((xb - 0.015, yc, (PASS_H + WR_H) / 2), (0.03, sp_w, WR_H - PASS_H))
    # carved crest on top
    w.box((xf + 0.04, yc, WR_H + 0.32), (0.08, WR_W * 0.55, 0.22), bevel=0.02)
    gd.cyl((xf - 0.005, yc, WR_H + 0.32), 0.06, 0.02, rot=(0, 90, 0), seg=14)
    # hanging rail + two robes pushed aside (cloth stand-ins)
    ir.cyl(((xf + xb) / 2, yc, WR_H - 0.3), 0.015, WR_W - 0.12, rot=(90, 0, 0), seg=8)
    robes = Batch()
    for s in (-1, 1):
        for k in range(2):
            yy = yc + s * (hw - 0.14 - k * 0.11)
            robes.cyl(((xf + xb) / 2, yy, WR_H - 0.3 - 0.75), 0.17 + k * 0.02, 1.5, r2=0.12, seg=10)
            robes.box(((xf + xb) / 2, yy, WR_H - 0.33), (0.3, 0.05, 0.04))
    robes.finish("Wardrobe_Robes", M["robe"], C, smooth=True)
    w.finish("Wardrobe_Carcass", M["wood"], C)
    ir.finish("Wardrobe_Rail", M["iron"], C)
    gd.finish("Wardrobe_Gold", M["gold"], C)

    hinges = {}
    # door leaves (each from its outer hinge towards the centre), panelled, iron hinges, ring pulls
    for tag, s, deg in (("L", -1, 100.0), ("R", 1, -100.0)):
        piv = bpy.data.objects.new(f"Wardrobe_Door_Hinge_{tag}", None)
        piv.empty_display_type = "SINGLE_ARROW"
        piv.empty_display_size = 0.3
        piv.location = (xf - 0.02, yc + s * (hw - 0.02), 0.22)
        piv["open_deg"] = deg
        C.objects.link(piv)
        d = -s
        lw = hw - 0.03
        b, i2 = Batch(), Batch()
        hh = WR_H - 0.3
        b.box((0, d * lw / 2, hh / 2), (0.04, lw, hh), bevel=0.008)
        for z0, z1 in ((0.12, 0.95), (1.08, hh - 0.12)):
            b.box((-0.03, d * lw / 2, (z0 + z1) / 2), (0.03, lw - 0.14, z1 - z0), bevel=0.012)
            b.box((-0.045, d * lw / 2, (z0 + z1) / 2), (0.015, lw - 0.26, z1 - z0 - 0.14), bevel=0.006)
        for z in (0.35, hh - 0.35):
            i2.box((-0.035, d * 0.13, z), (0.012, 0.24, 0.05))
        i2.cyl((-0.06, d * (lw - 0.1), 1.05), 0.035, 0.012, rot=(0, 90, 0), seg=12)
        i2.cyl((-0.065, d * (lw - 0.1), 1.0), 0.05, 0.01, rot=(0, 90, 0), seg=14)
        o1 = b.finish(f"Wardrobe_Door_{tag}", M["wood"], C)
        o2 = i2.finish(f"Wardrobe_Door_Iron_{tag}", M["iron"], C)
        for o in (o1, o2):
            o.parent = piv
        hinges[f"door_{tag}"] = piv
    # secret back panel: hinge on the south edge of the passage, swings -90 deg into the passage (+x)
    piv = bpy.data.objects.new("Wardrobe_Secret_Hinge", None)
    piv.empty_display_type = "SINGLE_ARROW"
    piv.empty_display_size = 0.3
    piv.location = (xb - 0.015, yc - sp_w / 2, 0.22)
    piv["open_deg"] = -90.0
    C.objects.link(piv)
    b = Batch()
    b.box((0, sp_w / 2, (PASS_H - 0.22) / 2), (0.03, sp_w - 0.01, PASS_H - 0.22))
    for z in (0.5, 1.2, 1.75):                                   # battens on the passage side
        b.box((0.03, sp_w / 2, z), (0.03, sp_w - 0.1, 0.09))
    o = b.finish("Wardrobe_Secret_Panel", M["wood_mid"], C)
    o.parent = piv
    hinges["secret"] = piv
    return hinges


def build_door(C, M):
    """Corridor door: oak planks, iron straps, ring pull. Hinge on the east jamb, opens into the room."""
    piv = bpy.data.objects.new("Study_Door_Hinge", None)
    piv.empty_display_type = "SINGLE_ARROW"
    piv.empty_display_size = 0.4
    piv.location = (DOOR_X + DOOR_W / 2 - 0.02, Y_S - 0.12, 0.0)
    piv["open_deg"] = -90.0
    C.objects.link(piv)
    b, ir = Batch(), Batch()
    lw = DOOR_W - 0.04
    n = 6
    for i in range(n):
        b.box((-(i + 0.5) * lw / n, 0, DOOR_H / 2 - 0.01), (lw / n - 0.008, 0.08, DOOR_H - 0.02), bevel=0.006)
    for z in (0.4, 1.35, 2.25):
        ir.box((-lw * 0.42, 0.05, z), (lw * 0.82, 0.015, 0.07))
        ir.cyl((-0.02, 0.0, z), 0.04, 0.22, seg=8)
        for k in range(4):
            ir.sphere((-(0.1 + k * 0.28), 0.06, z), 0.018, seg=6, rings=4)
    ir.cyl((-lw + 0.15, 0.06, 1.1), 0.05, 0.012, rot=(90, 0, 0), seg=12)
    ir.cyl((-lw + 0.15, 0.075, 1.02), 0.08, 0.012, rot=(90, 0, 0), seg=14)
    for o in (b.finish("Study_Door_Leaf", M["wood_mid"], C), ir.finish("Study_Door_Iron", M["iron"], C)):
        o.parent = piv
    return piv


# ----------------------------------------------------------------------------- furniture + props
def _books_on_shelf(books, gold, rnd, F, u0, u1, z, depth, max_h):
    """Fill a shelf run u0..u1 (frame F) with spines: varied widths/heights, a gap now and then, a few
    leaning volumes and the odd lying stack. Adds a gold band to some spines."""
    u = u0 + 0.02
    while u < u1 - 0.04:
        r = rnd.random()
        if r < 0.06:                        # gap
            u += rnd.uniform(0.06, 0.18)
            continue
        if r < 0.12:                        # lying stack
            sw = rnd.uniform(0.18, 0.26)
            if u + sw > u1 - 0.02:
                break
            zz = z
            for _ in range(rnd.randint(2, 4)):
                th = rnd.uniform(0.03, 0.06)
                F.box(books[rnd.randrange(len(books))], u + sw / 2, depth / 2 - 0.03, zz + th / 2,
                      sw, depth * rnd.uniform(0.7, 0.85), th, rot=(0, 0, rnd.uniform(-4, 4)))
                zz += th
            u += sw + 0.02
            continue
        bw = rnd.uniform(0.028, 0.075)
        bh = min(max_h - 0.02, rnd.uniform(0.2, 0.34))
        dd = depth * rnd.uniform(0.7, 0.9)
        lean = 0.0
        if r > 0.95:
            lean = rnd.uniform(8, 16)
        bi = rnd.randrange(len(books))
        F.box(books[bi], u + bw / 2, depth - dd / 2 - 0.02, z + bh / 2, bw, dd, bh, rot=(0, lean, 0))
        if rnd.random() < 0.35:
            for zb in (0.12, 0.8):
                F.box(gold, u + bw / 2, depth - 0.018, z + bh * zb, bw * 1.02, 0.006, 0.01)
        u += bw + 0.002


def build_bookcase(M, books, gold, wood, rnd, origin, facing, width, height=3.3, depth=0.42, shelves=7):
    F = Frame(origin, facing)
    # carcass
    for s in (-1, 1):
        F.box(wood, s * (width / 2 - 0.04), depth / 2, height / 2, 0.08, depth, height, bevel=0.01)
    F.box(wood, 0, 0.02, height / 2, width, 0.04, height)                                   # back
    F.box(wood, 0, depth / 2 + 0.02, height + 0.07, width + 0.14, depth + 0.1, 0.14, bevel=0.02)   # cornice
    F.box(wood, 0, depth / 2, 0.08, width, depth, 0.16, bevel=0.01)                          # plinth
    pitch = (height - 0.3) / shelves
    for i in range(shelves + 1):
        z = 0.16 + i * pitch
        F.box(wood, 0, depth / 2, z, width - 0.1, depth - 0.02, 0.035)
        F.box(wood, 0, depth - 0.02, z - 0.02, width - 0.1, 0.04, 0.07, bevel=0.008)       # front lip
        if i < shelves:
            _books_on_shelf(books, gold, rnd, F, -width / 2 + 0.08, width / 2 - 0.08, z + 0.02, depth, pitch - 0.04)
    # vertical divider
    F.box(wood, 0, depth / 2, height / 2, 0.05, depth - 0.04, height - 0.2)


def build_furniture(Cp, M):
    rnd = random.Random(11)
    wood, wmid, ir, gd, pew = Batch(), Batch(), Batch(), Batch(), Batch()
    books = [Batch() for _ in M["books"]]
    gold_b = Batch()
    leather, cush, parch, wax = Batch(), Batch(), Batch(), Batch()
    # ---- bookcases: north wall both sides of the window, east wall south of the wardrobe
    build_bookcase(M, books, gold_b, wood, rnd, (-2.65, Y_N, 0), "-y", 2.9)
    build_bookcase(M, books, gold_b, wood, rnd, (2.65, Y_N, 0), "-y", 2.9)
    build_bookcase(M, books, gold_b, wood, rnd, (X_E, 2.65, 0), "-x", 2.5)

    # ---- map table
    tx, ty = TABLE
    wood.box((tx, ty, TABLE_H - 0.04), (TABLE_W, TABLE_D, 0.08), bevel=0.02)
    wood.box((tx, ty, TABLE_H - 0.14), (TABLE_W - 0.2, TABLE_D - 0.2, 0.14))                    # apron
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = tx + sx * (TABLE_W / 2 - 0.2), ty + sy * (TABLE_D / 2 - 0.18)
            wood.box((lx, ly, 0.05), (0.16, 0.16, 0.1), bevel=0.01)
            wood.cyl((lx, ly, 0.3), 0.07, 0.42, r2=0.055, seg=12)
            wood.sphere((lx, ly, 0.56), 0.085, seg=12, rings=8)
            wood.cyl((lx, ly, 0.68), 0.055, 0.2, r2=0.07, seg=12)
            wood.box((lx, ly, 0.79), (0.12, 0.12, 0.06))
    for sy in (-1, 1):
        wood.box((tx, ty + sy * (TABLE_D / 2 - 0.18), 0.18), (TABLE_W - 0.4, 0.06, 0.06))
    wood.box((tx, ty, 0.18), (0.06, TABLE_D - 0.36, 0.06))
    # the campaign map (parchment with painted map) + a second rolled map + loose sheets
    mp = et.uv_plane("Campaign_Map", Cp, M["map"], (tx - 0.1, ty + 0.03, TABLE_H + 0.003), (1.9, 1.08), rot=(0, 0, 0))
    mp.rotation_euler = (0, 0, math.radians(-1.5))
    parch.cyl((tx + 0.98, ty + 0.45, TABLE_H + 0.04), 0.04, 0.9, rot=(90, 0, 8), seg=12)
    parch.box((tx - 1.02, ty - 0.48, TABLE_H + 0.004), (0.34, 0.26, 0.004), rot=(0, 0, 12))
    parch.box((tx - 0.98, ty - 0.42, TABLE_H + 0.008), (0.3, 0.24, 0.004), rot=(0, 0, -6))
    # weights on the map corners (iron)
    for (ux, uy) in ((-1.0, -0.5), (0.82, -0.5), (-1.0, 0.56), (0.82, 0.56)):
        ir.cyl((tx + ux, ty + uy, TABLE_H + 0.02), 0.035, 0.04, seg=10)
    # regiment markers: burgundy (imperial), black (Varkhazan), gold (command)
    mk_i, mk_e = Batch(), Batch()
    rr = random.Random(5)
    for k in range(9):
        x, y = tx - 0.65 + rr.uniform(-0.15, 0.55), ty + rr.uniform(-0.35, 0.25)
        mk_i.cyl((x, y, TABLE_H + 0.025), 0.022, 0.05, seg=10)
        mk_i.sphere((x, y, TABLE_H + 0.06), 0.02, seg=8, rings=5)
    for k in range(7):
        x, y = tx + 0.3 + rr.uniform(-0.1, 0.45), ty + rr.uniform(-0.3, 0.4)
        mk_e.cyl((x, y, TABLE_H + 0.03), 0.026, 0.06, r2=0.016, seg=6)
        mk_e.box((x, y, TABLE_H + 0.068), (0.04, 0.012, 0.016))
    for (x, y) in ((tx - 0.2, ty + 0.05), (tx + 0.15, ty - 0.12)):
        gd.cyl((x, y, TABLE_H + 0.035), 0.025, 0.07, r2=0.012, seg=10)
        gd.sphere((x, y, TABLE_H + 0.078), 0.018, seg=8, rings=5)
    mk_i.finish("Map_Markers_Imperial", M["marker_imp"], Cp, smooth=True)
    mk_e.finish("Map_Markers_Varkhazan", M["marker_enemy"], Cp)
    # three-branch iron candelabrum at the table's north edge
    cx, cy = tx - 0.55, ty + 0.55
    ir.cyl((cx, cy, TABLE_H + 0.02), 0.09, 0.04, seg=14)
    ir.cyl((cx, cy, TABLE_H + 0.22), 0.016, 0.38, seg=8)
    ir.box((cx, cy, TABLE_H + 0.4), (0.4, 0.02, 0.02))
    candle_pts = []
    for dx, hh in ((-0.19, 0.42), (0.0, 0.5), (0.19, 0.42)):
        ir.cyl((cx + dx, cy, TABLE_H + hh - 0.01), 0.032, 0.02, seg=10)
        ln = rnd.uniform(0.12, 0.2)
        wax.cyl((cx + dx, cy, TABLE_H + hh + ln / 2), 0.017, ln, seg=10)
        candle_pts.append((cx + dx, cy, TABLE_H + hh + ln + 0.03))
    for dx in (-0.19, 0.19):
        ir.box((cx + dx, cy, TABLE_H + 0.4 + 0.012), (0.02, 0.02, 0.04))
    # the jug and Adrian's cup (cup: own object parented to the 'Cup' empty -> animate the fall)
    jx, jy = tx + 1.05, ty - 0.2
    pew.cyl((jx, jy, TABLE_H + 0.12), 0.07, 0.22, r2=0.055, seg=16)
    pew.cyl((jx, jy, TABLE_H + 0.25), 0.05, 0.05, r2=0.06, seg=16)
    pew.box((jx + 0.08, jy, TABLE_H + 0.15), (0.02, 0.015, 0.16))
    cup_e = bpy.data.objects.new("Cup", None)
    cup_e.empty_display_type = "PLAIN_AXES"
    cup_e.empty_display_size = 0.08
    cup_e.location = (CUP[0], CUP[1], TABLE_H)
    Cp.objects.link(cup_e)
    cb = Batch()
    cb.cyl((0, 0, 0.006), 0.035, 0.012, seg=16)
    cb.cyl((0, 0, 0.05), 0.008, 0.08, seg=8)
    cb.cyl((0, 0, 0.125), 0.024, 0.07, r2=0.04, seg=16)
    co = cb.finish("Adrian_Cup", M["pewter"], Cp, smooth=True)
    co.parent = cup_e
    # ---- chairs: two high-backed chairs at the table, a leather armchair by the fire
    def chair(x, y, rz, b=wmid, c=cush):
        F = Frame((x, y, 0), {0: "-y", 90: "+x", 180: "+y", -90: "-x"}[rz])
        F.box(b, 0, 0, 0.46, 0.5, 0.48, 0.05, bevel=0.01)
        for su in (-1, 1):
            for sd in (-1, 1):
                F.box(b, su * 0.21, sd * 0.2, 0.22, 0.05, 0.05, 0.44)
            F.box(b, su * 0.21, -0.22, 0.85, 0.06, 0.06, 0.8)
        F.box(b, 0, -0.22, 1.22, 0.52, 0.06, 0.1, bevel=0.015)
        F.box(b, 0, -0.22, 0.9, 0.38, 0.03, 0.5)
        F.box(c, 0, 0.01, 0.5, 0.44, 0.42, 0.04, bevel=0.015)
    chair(tx - 0.6, ty - TABLE_D / 2 - 0.25, 180)      # south side (Kaelen's), faces north
    chair(tx + TABLE_W / 2 + 0.35, ty + 0.25, -90)    # east end (Adrian's), faces west: pushed back
    # armchair (leather) by the fire, angled towards the hearth
    F = Frame((-2.65, 3.0, 0), "-y")
    F.R = Matrix.Rotation(math.radians(-150), 3, "Z")
    F.rz = -150
    F.box(leather, 0, 0, 0.3, 0.8, 0.78, 0.3, bevel=0.06)
    F.box(leather, 0, -0.34, 0.75, 0.78, 0.16, 0.9, bevel=0.06)
    for su in (-1, 1):
        F.box(leather, su * 0.36, 0, 0.55, 0.14, 0.76, 0.32, bevel=0.05)
    F.box(cush, 0, 0.05, 0.5, 0.6, 0.6, 0.12, bevel=0.05)
    for su in (-1, 1):
        for sd in (-1, 1):
            F.box(wmid, su * 0.33, sd * 0.33, 0.06, 0.08, 0.08, 0.12)
    # small side table by the armchair with a pewter cup + a book
    wood.cyl((-3.25, 2.2, 0.62), 0.26, 0.04, seg=20)
    wood.cyl((-3.25, 2.2, 0.31), 0.04, 0.6, seg=10)
    wood.cyl((-3.25, 2.2, 0.03), 0.18, 0.06, seg=16)
    pew.cyl((-3.2, 2.12, 0.69), 0.03, 0.1, r2=0.035, seg=14)
    books[0].box((-3.32, 2.26, 0.66), (0.22, 0.16, 0.04), rot=(0, 0, 20))
    # ---- writing desk under the window, chair facing north
    dx, dy = DESK
    wood.box((dx, dy, 0.76), (1.8, 0.8, 0.06), bevel=0.015)
    for s in (-1, 1):
        wood.box((dx + s * 0.62, dy, 0.37), (0.5, 0.74, 0.72))                             # drawer pedestals
        for k in range(3):
            wmid.box((dx + s * 0.62, dy - 0.375, 0.13 + k * 0.23), (0.44, 0.02, 0.2), bevel=0.01)
            ir.cyl((dx + s * 0.62, dy - 0.39, 0.13 + k * 0.23), 0.012, 0.03, rot=(90, 0, 0), seg=8)
    chair(dx, dy - 0.85, 180)
    # desk dressing: book stacks, open book, papers, inkwell + quill, seal, two candlesticks
    zt = 0.79
    for i, (bx, by, n) in enumerate(((dx - 0.72, dy + 0.18, 4), (dx + 0.7, dy + 0.2, 3))):
        z = zt
        for k in range(n):
            th = rnd.uniform(0.04, 0.07)
            books[(i * 3 + k) % len(books)].box((bx, by, z + th / 2), (rnd.uniform(0.24, 0.3), rnd.uniform(0.18, 0.22), th),
                                                rot=(0, 0, rnd.uniform(-10, 10)))
            z += th
    leather.box((dx - 0.1, dy - 0.05, zt + 0.01), (0.46, 0.32, 0.02), rot=(0, 0, 4))
    parch.box((dx - 0.21, dy - 0.05, zt + 0.025), (0.21, 0.3, 0.012), rot=(0, -4, 4))
    parch.box((dx + 0.01, dy - 0.03, zt + 0.025), (0.21, 0.3, 0.012), rot=(0, 4, 4))
    parch.box((dx + 0.32, dy - 0.15, zt + 0.003), (0.22, 0.3, 0.004), rot=(0, 0, -14))
    parch.box((dx + 0.36, dy - 0.12, zt + 0.007), (0.22, 0.3, 0.004), rot=(0, 0, -5))
    pew.cyl((dx + 0.45, dy + 0.05, zt + 0.03), 0.04, 0.06, seg=14)                           # inkwell
    parch.cyl((dx + 0.47, dy + 0.1, zt + 0.15), 0.004, 0.3, rot=(25, 10, 0), seg=6)           # quill
    gd.cyl((dx + 0.2, dy + 0.2, zt + 0.04), 0.02, 0.08, seg=10)                               # seal
    for sx in (-0.45, 0.62):
        ir.cyl((dx + sx, dy + 0.25, zt + 0.01), 0.05, 0.02, seg=12)
        ir.cyl((dx + sx, dy + 0.25, zt + 0.07), 0.012, 0.12, seg=8)
        ir.cyl((dx + sx, dy + 0.25, zt + 0.135), 0.028, 0.012, seg=10)
        ln = 0.14 if sx < 0 else 0.09
        wax.cyl((dx + sx, dy + 0.25, zt + 0.14 + ln / 2), 0.016, ln, seg=10)
        candle_pts.append((dx + sx, dy + 0.25, zt + 0.14 + ln + 0.03))
    # mantel dressing: candlesticks + a small bronze box + a pair of books
    xm = X_W + FP_D + 0.17
    for yy in (FP_Y - 1.05, FP_Y + 1.05):
        ir.cyl((xm, yy, FP_OH + 0.53), 0.05, 0.04, seg=12)
        ir.cyl((xm, yy, FP_OH + 0.65), 0.014, 0.22, seg=8)
        wax.cyl((xm, yy, FP_OH + 0.84), 0.018, 0.16, seg=10)
        candle_pts.append((xm, yy, FP_OH + 0.92 + 0.03))
    gd.box((xm, FP_Y + 0.4, FP_OH + 0.57), (0.14, 0.22, 0.12), bevel=0.01)
    books[3].box((xm, FP_Y - 0.4, FP_OH + 0.64), (0.2, 0.05, 0.26), rot=(0, 0, 0))
    books[1].box((xm, FP_Y - 0.46, FP_OH + 0.63), (0.2, 0.05, 0.24), rot=(10, 0, 0))
    # andirons + logs
    for s in (-1, 1):
        ir.box((X_W + 0.25, FP_Y + s * 0.38, 0.12), (0.7, 0.04, 0.05))
        ir.cyl((X_W + 0.62, FP_Y + s * 0.38, 0.17), 0.03, 0.3, seg=8)
        ir.sphere((X_W + 0.62, FP_Y + s * 0.38, 0.34), 0.045, seg=8, rings=6)
    logs = Batch()
    logs.cyl((X_W + 0.2, FP_Y - 0.05, 0.2), 0.08, 1.0, rot=(90, 0, 4), seg=9)
    logs.cyl((X_W + 0.38, FP_Y + 0.05, 0.2), 0.075, 0.95, rot=(90, 0, -6), seg=9)
    logs.cyl((X_W + 0.3, FP_Y, 0.34), 0.07, 0.8, rot=(90, 0, 25), seg=9)
    logs.finish("Fire_Logs", M["wood"], Cp)
    # house banner on the east wall north of the wardrobe
    ban = et.cloth_banner("House_Banner", Cp, M["banner"], (X_E - 0.08, 8.15, 3.9), 0.95, 2.9, facing="-x",
                          sway=0.0, seed=4, subdiv=(6, 16))
    ir.cyl((X_E - 0.1, 8.15, 3.95), 0.02, 1.2, rot=(90, 0, 0), seg=8)
    for s in (-1, 1):
        gd.sphere((X_E - 0.1, 8.15 + s * 0.6, 3.95), 0.035, seg=8, rings=5)
    # rug
    et.uv_plane("Rug", Cp, M["rug"], (TABLE[0], TABLE[1] - 0.1, 0.006), (4.2, 3.0), rot=(0, 0, 0))

    wood.finish("Furniture_Wood", M["wood"], Cp)
    wmid.finish("Furniture_Oak", M["wood_mid"], Cp)
    ir.finish("Props_Iron", M["iron"], Cp)
    gd.finish("Props_Gold", M["gold"], Cp, smooth=True)
    pew.finish("Props_Pewter", M["pewter"], Cp, smooth=True)
    gold_b.finish("Book_Gold_Bands", M["gold"], Cp)
    leather.finish("Props_Leather", M["leather"], Cp)
    cush.finish("Props_Cushions", M["cushion"], Cp)
    parch.finish("Props_Parchment", M["parch"], Cp)
    wax.finish("Candles_Wax", M["wax"], Cp, smooth=True)
    for i, b in enumerate(books):
        b.finish(f"Books_{i}", M["books"][i], Cp)
    return candle_pts, cup_e


def build_fire_fx(Ca, M, candle_pts, Cl=None):
    """Painted animated fire (lib/fx_fire, no ink: Ca is ink-excluded): a hearth fire on the logs (row along
    the opening, coal bed, embers) and a candle flame on every candle. The room's fire / candle lights stay in
    build_lights (one light per group); only the two mantel candles get their own faint flicker light."""
    objs = []
    r = fx_fire.make_flame("Fire_Hearth", (X_W + 0.3, FP_Y, 0.2), kind="hearth", size=0.62, width=1.05, seed=4,
                           light=False, coll=Ca, embers=16)
    r["flame"].rotation_euler.z = math.radians(90)          # the row of tongues runs along the opening (y)
    objs.append(r["flame"])
    for i, (x, y, z) in enumerate(candle_pts):
        mantel = i >= 5
        r = fx_fire.make_flame(f"Candle_Flame_{i}", (x, y, z - 0.028), kind="candle", seed=11 + i * 3,
                               light=mantel and Cl is not None, coll=Ca, light_coll=Cl, energy=2.5,
                               light_color=(1.0, 0.66, 0.34))
        objs.append(r["flame"])
    return objs


def build_moon_shaft(Ca, M):
    """One faint moon shaft from the window (crossed cards) + a few motes; reuses the throne-room shaft
    material (UV u across, v along, per-face 'amt')."""
    d = MOON_DIR.normalized()
    yf = Y_N + 0.1
    w = WIN_W
    z0, z1 = WIN_Z[0], WIN_Z[1] + w / 2 * 0.7
    corners = [Vector((WIN_X - w / 2, yf, z0)), Vector((WIN_X + w / 2, yf, z0)),
               Vector((WIN_X + w / 2, yf, z1)), Vector((WIN_X - w / 2, yf, z1))]
    ends = [c + d * ((c.z - 0.0) / -d.z) for c in corners]
    vs, fs, uvs = [], [], []
    for (a, b) in ((0, 2), (1, 3)):
        base = len(vs)
        vs += [corners[a], corners[b], ends[b], ends[a]]
        fs.append((base, base + 1, base + 2, base + 3))
        uvs.append(((0, 0), (1, 0), (1, 1), (0, 1)))
    me = bpy.data.meshes.new("Moon_Shaft")
    me.from_pydata([tuple(v) for v in vs], [], fs)
    uvl = me.uv_layers.new()
    for p, u in zip(me.polygons, uvs):
        for k, li in enumerate(p.loop_indices):
            uvl.data[li].uv = u[k]
    att = me.attributes.new("amt", "FLOAT", "FACE")
    att.data.foreach_set("value", [1.0, 1.0])
    me.materials.append(M["shaft"])
    o = bpy.data.objects.new("Moon_Shaft", me)
    Ca.objects.link(o)
    o.visible_shadow = False
    return o


def build_marks(Cm):
    def mk(name, loc, rot_z=0.0, kind="ARROWS", size=0.4):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = loc
        e.rotation_euler = (0, 0, math.radians(rot_z))
        Cm.objects.link(e)
        return e
    tx, ty = TABLE
    m = {}
    # facing = local -Y: rot 180 -> faces +y (north), 90 -> faces +x, -90 -> faces -x, 0 -> faces -y
    m["KAELEN_MAP"] = mk("KAELEN_MAP", (tx - 0.25, ty - TABLE_D / 2 - 0.38, 0), 180)
    m["ADRIAN_MAP"] = mk("ADRIAN_MAP", (tx + TABLE_W / 2 + 0.35, ty - 0.42, 0), -90)
    m["ADRIAN_COLLAPSE"] = mk("ADRIAN_COLLAPSE", (tx + 1.75, ty - 1.15, 0), -120)    # on the floor by the table
    m["CUP_MARK"] = mk("CUP_MARK", (CUP[0], CUP[1], TABLE_H), 0, "PLAIN_AXES", 0.1)
    m["CUP_FLOOR_MARK"] = mk("CUP_FLOOR_MARK", (CUP[0] + 0.55, CUP[1] - 0.75, 0.0), 0, "PLAIN_AXES", 0.1)
    m["FIRE_MARK"] = mk("FIRE_MARK", (X_W + FP_D + 0.9, FP_Y - 0.9, 0), 60)
    m["DESK_SEAT"] = mk("DESK_SEAT", (DESK[0], DESK[1] - 0.85, 0.5), 180)
    m["DOOR_INSIDE"] = mk("DOOR_INSIDE", (DOOR_X, Y_S + 1.0, 0), 0)
    m["DOOR_EXIT"] = mk("DOOR_EXIT", (DOOR_X, Y_S - WALL_T - 0.6, 0), 0)
    m["WARDROBE_FRONT"] = mk("WARDROBE_FRONT", (X_E - WR_D - 0.7, WR_Y, 0), 90)
    m["WARDROBE_INSIDE"] = mk("WARDROBE_INSIDE", (X_E - WR_D / 2, WR_Y + 0.1, 0.2), 90)
    m["PASSAGE_START"] = mk("PASSAGE_START", (X_E + WALL_T + 0.4, WR_Y, 0), 90)
    m["PASSAGE_END"] = mk("PASSAGE_END", (PASS_X1 - 0.3, WR_Y, PASS_Z), 90)
    # the connection point for corridors.py: local +X of the empty points along the passage into the dark
    # convention (see portal_matrix): origin on the passage floor centre line, local +Y = into the passage
    p = mk("STUDY_PASSAGE_PORTAL", (0, 0, 0), 0, "ARROWS", 0.6)
    p.matrix_world = portal_matrix()
    m["STUDY_PASSAGE_PORTAL"] = p
    return m


def portal_matrix():
    """World matrix of the passage end, in the convention corridors.py uses: origin on the passage floor centre
    line, local +Y = the direction you walk into the passage, Z up."""
    return Matrix.Translation((PASS_X1, WR_Y, PASS_Z)) @ Matrix.Rotation(math.radians(-90), 4, "Z")


def build_proxies(Cp, M, marks):
    hero, other = Batch(), Batch()
    for name, b, h, r in (("KAELEN_MAP", hero, 1.83, 0.21), ("ADRIAN_MAP", other, 1.78, 0.2)):
        x, y, z = marks[name].location
        _capsule(b, x, y, z, h, r)
    hero.finish("Standin_Kaelen_183", M["proxy_hero"], Cp, smooth=True)
    other.finish("Standin_Adrian_178", M["proxy"], Cp, smooth=True)


def build_world(sc):
    w = bpy.data.worlds.new("Study_Ambient")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.06, 0.04, 0.035, 1)
    bg.inputs["Strength"].default_value = 0.06
    return w


def build_lights(Cl, candle_pts):
    L = {}
    # hearth: flickering key + a broad soft spill so the room reads warm
    # the key sits IN the firebox and is a wide spot aimed into the room: the opening frames the light (the
    # surround's face stays in its own shadow instead of being washed flat and pale by a lamp in front of
    # it), and a low specular factor keeps the polished floor from mirroring a hard hotspot
    L["fire"] = et.flicker_light("Fire_Key", Cl, (X_W + 0.12, FP_Y, 0.62), 900, color=(1.0, 0.5, 0.2),
                                 radius=0.3, seed=1, amount=0.22)
    tr.fire_spot(L["fire"], (X_W + 3.0, FP_Y, 0.9), size_deg=172, blend=0.75, spec=0.2)
    L["fire2"] = et.flicker_light("Fire_Spill", Cl, (X_W + FP_D + 0.35, FP_Y - 0.1, 0.45), 150,
                                  color=(1.0, 0.58, 0.28), radius=0.6, seed=3, amount=0.18, shadow=False)
    tr.fire_spot(L["fire2"], (X_W + 3.5, FP_Y - 0.4, 1.6), size_deg=175, blend=1.0, spec=0.0)
    # the sooty firebox itself: a faint warm glow from the flames on its back and cheeks
    L["firebox"] = et.flicker_light("Firebox_Glow", Cl, (X_W + 0.05, FP_Y, 0.55), 10, color=(1.0, 0.45, 0.16),
                                    radius=0.3, seed=2, amount=0.25, shadow=False)
    L["firebox"].data.specular_factor = 0.0
    # candelabrum (one light for three flames) + the desk candles
    cx = sum(p[0] for p in candle_pts[:3]) / 3
    cy = candle_pts[0][1]
    cz = max(p[2] for p in candle_pts[:3])
    L["candles"] = et.flicker_light("Candelabrum_Light", Cl, (cx, cy, cz + 0.04), 70, color=(1.0, 0.66, 0.34),
                                    radius=0.08, seed=5, amount=0.12)
    dx = sum(p[0] for p in candle_pts[3:5]) / 2
    L["desk"] = et.flicker_light("Desk_Candles", Cl, (dx, candle_pts[3][1], candle_pts[3][2] + 0.03), 30,
                                 color=(1.0, 0.66, 0.34), radius=0.06, seed=7, amount=0.12)
    # moonlight through the window only (the room is closed): cold, hard, low
    md = bpy.data.lights.new("Moonlight", "SUN")
    md.energy = 3.2
    md.color = (0.55, 0.68, 1.0)
    md.angle = math.radians(0.6)
    mo = bpy.data.objects.new("Moonlight", md)
    Cl.objects.link(mo)
    mo.rotation_euler = MOON_DIR.to_track_quat("-Z", "Y").to_euler()
    L["moon"] = mo
    # faint cool bounce from the window side so the shadow side of the room is blue-brown, not black
    bd = bpy.data.lights.new("Moon_Bounce", "AREA")
    bd.energy = 14
    bd.color = (0.5, 0.6, 0.9)
    bd.size, bd.size_y = 4.0, 2.0
    bd.shape = "RECTANGLE"
    bd.use_shadow = False
    bo = bpy.data.objects.new("Moon_Bounce", bd)
    Cl.objects.link(bo)
    bo.location = (0.5, Y_N - 1.2, 3.5)
    bo.rotation_euler = (Vector((0.5, 4.0, 0.5)) - bo.location).to_track_quat("-Z", "Y").to_euler()
    L["bounce"] = bo
    pd = bpy.data.lights.new("Passage_Spill", "AREA")
    pd.energy = 22
    pd.color = (1.0, 0.6, 0.32)
    pd.size, pd.size_y = 0.8, 1.8
    pd.shape = "RECTANGLE"
    pd.use_shadow = False
    pd.specular_factor = 0.2           # (its glint in the damp seeps printed bright vertical stripes)
    po = bpy.data.objects.new("Passage_Spill", pd)
    Cl.objects.link(po)
    po.location = (X_E + WALL_T + 0.05, WR_Y, 1.0)
    po.rotation_euler = (0, math.radians(-90), 0)          # area emits along local -Z -> +x
    L["passage_spill"] = po
    # the passage itself: a whisper of cold air-light along the ceiling (no shadow) so the rubble walls,
    # props and steps read in silhouette against the warm opening instead of sinking to black
    cd = bpy.data.lights.new("Passage_Cool_Fill", "AREA")
    cd.energy = 3
    cd.color = (0.5, 0.6, 0.8)
    cd.size, cd.size_y = PASS_X1 - X_E - WALL_T, 0.5
    cd.shape = "RECTANGLE"
    cd.use_shadow = False
    cd.specular_factor = 0.4
    co = bpy.data.objects.new("Passage_Cool_Fill", cd)
    Cl.objects.link(co)
    co.location = ((X_E + WALL_T + PASS_X1) / 2, WR_Y, PASS_Z + PASS_H - 0.08)      # under the low ceiling
    L["passage_fill"] = co
    return L


# landscape 16:9 cameras: (lens, location, look-at)
CAM_SPECS = {
    # establishing: from the south-west corner across the map table to the wardrobe, window and desk
    "CAM_Wide_24": (24, (-3.55, 0.55, 1.95), (1.6, 6.4, 1.25)),
    # reverse wide from the wardrobe side: the fireplace, the armchair and the north bookcase
    "CAM_Reverse_28": (28, (3.2, 7.6, 1.85), (-3.4, 3.6, 1.0)),
    # medium two-shot from the north side of the table: Kaelen (south side) and Adrian (east end) face camera
    "CAM_Map_50": (50, (-2.0, 6.9, 1.75), (0.55, 3.45, 1.25)),
    # insert: map, markers and Adrian's cup, steep from above the north edge
    "CAM_Insert_85": (85, (0.15, 6.05, 2.4), (0.45, 4.05, 0.92)),
    # low angle from the floor by the collapse mark: table edge, cup, beams overhead
    "CAM_Low_21": (21, (2.45, 1.45, 0.22), (0.2, 4.6, 1.7)),
    # from inside the concealed passage back through the open wardrobe into the firelit room (silhouettes)
    "CAM_Passage_24": (24, (7.1, WR_Y + 0.08, PASS_Z + 1.45), (0.0, WR_Y - 0.6, 1.25)),
}


def build_cameras(Cc):
    return {n: et.camera(n, Cc, lens, loc, look) for n, (lens, loc, look) in CAM_SPECS.items()}


def set_open(hinges, door=0.0, wardrobe=0.0, secret=0.0):
    """Convenience: 0..1 open fractions for the corridor door, the wardrobe leaves and the secret panel."""
    hinges["door"].rotation_euler.z = math.radians(hinges["door"]["open_deg"] * door)
    for t in ("door_L", "door_R"):
        hinges[t].rotation_euler.z = math.radians(hinges[t]["open_deg"] * wardrobe)
    hinges["secret"].rotation_euler.z = math.radians(hinges["secret"]["open_deg"] * secret)


def build(sc=None, proxies=True, atmos=True):
    """Build the prince's study into scene `sc`. Returns dict(cams, marks, hinges, cup, lights, portal)."""
    sc = sc or bpy.context.scene
    root = et.collection("STUDY", sc.collection)
    C = et.collection("STUDY_Architecture", root)
    Cp = et.collection("STUDY_Props", root)
    Ca = et.collection("STUDY_Atmos", root)
    Cl = et.collection("STUDY_Lights", root)
    Cc = et.collection("STUDY_Cams", root)
    Cm = et.collection("STUDY_Marks", root)
    Cx = et.collection("STUDY_Proxies", root)
    M = _mats()
    build_world(sc)
    build_architecture(C, Ca, M)
    build_passage(C, M, Ca)
    hinges = build_wardrobe(C, M)
    hinges["door"] = build_door(C, M)
    candle_pts, cup = build_furniture(Cp, M)
    build_fire_fx(Ca, M, candle_pts, Cl)
    if atmos:
        build_moon_shaft(Ca, M)
    marks = build_marks(Cm)
    if proxies:
        build_proxies(Cx, M, marks)
    lights = build_lights(Cl, candle_pts)
    cams = build_cameras(Cc)
    ls = et.ink_exclude_setup(sc, Ca)
    tr._dark_ink(ls)
    tr.setup_eevee(sc)
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.fps = 24
    sc.camera = cams["CAM_Wide_24"]
    return {"cams": cams, "marks": marks, "hinges": hinges, "cup": cup, "lights": lights,
            "portal": marks["STUDY_PASSAGE_PORTAL"]}


if __name__ == "__main__":
    build(bpy.context.scene)
