"""ENV-03 — Palace corridors (Film 002 — The Dead Emperor). Scenes 02 (night: Kaelen runs the empty corridor to
the emperor's chamber), 06 (Adrian goes from the study through the concealed service passage to the
bedchamber) and 10 (morning: smoke, servants fleeing, the old imperial guard at the doors).

build(sc, mood="day"|"night") creates, in the studio's painted look (lib/look + lib/style):
  PUBLIC CORRIDOR (palette "pale stone + gold", light "daylight through arches")
  * 36 m long, 5.2 m wide, a barrel vault (crown 9.6 m) with transverse ribs over eight bays
  * west wall: one tall round-headed window per bay (deep reveals, leaded glass); hard low sun through
    them throws a rhythm of light stripes across the floor and up the east wall (+ faked shafts, dust)
  * east wall: a blind arch per bay with a dark marble panel, pilasters with iron torch brackets
    (lit at night: flickering, the only warm light), one blind-arch panel is the HIDDEN DOOR into the
    service passage (Corr_Hidden_Door_Hinge)
  * pale polished slab floor, a burgundy runner with gold borders, a mosaic frieze (burgundy + gold)
  * north end: tall double doors (Corr_Door_Hinge_L / _R) to the imperial apartments; south end: an open
    arch into a dim cross hall
  SERVICE PASSAGE (palette "damp grey", light "lantern")
  * 0.95 m wide, 2.5 m high, inside the thickness of the east wall: damp rough stone, flagstones, timber
    props and lintels, drip stains; it starts at SVC_PORTAL (y = -6, matches study.STUDY_PASSAGE_PORTAL),
    passes the hidden door (light leaks around its edges and through a spy slit) and ends at a low door
    to the emperor's bedchamber (SVC_END_DOOR, Svc_End_Door_Hinge)
  * the single light: a carried lantern (empty SVC_Lantern: mesh + point light are its children ->
    parent the empty to a hand bone or keyframe it)
  * cameras: CAM_Pub_Wide_24, CAM_Pub_Low_18, CAM_Pub_Side_35, CAM_Pub_Doors_85, CAM_Svc_Wide_21,
    CAM_Svc_Lantern_35

Local layout (metres, before alignment): +Y = north (along the corridor), corridor centre line x = 0,
floor z = 0. Everything hangs under the empty CORRIDORS_Root; align_to_study(res, study_res) moves the root so
SVC_PORTAL sits on the study's passage portal (the passage then continues seamlessly from the wardrobe).

Walk paths (start/end empties, facing = local -Y of the empty, as in throne_room.py): PUB_RUN_START/END
(Kaelen's run), PUB_FLEE_START/END (servants fleeing south), PUB_GUARD_L/R (doors), SVC_WALK_START/END
(study -> hidden door), SVC_DOOR_START/END (hidden door -> bedchamber door), PUB_HIDDEN_DOOR, SVC_SPY.

Hinges ("open_deg" custom property = the signed angle that opens it; 0 = closed): Corr_Door_Hinge_L (+90),
Corr_Door_Hinge_R (-90), Corr_Hidden_Door_Hinge (+80, swings into the passage),
Svc_End_Door_Hinge (-95).

Collections: CORR (all), CORR_Public, CORR_Service, CORR_Atmos (glass, shafts, flames, leaks: no ink),
CORR_Lights, CORR_Cams, CORR_Marks, CORR_Proxies.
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
import fx_fire  # noqa: E402
from study import _wall_holes, _round_head  # noqa: E402
from study import damp_stone, damp_timber, cobweb_mat, passage_dressing  # noqa: E402

# ----------------------------------------------------------------------------- layout constants
X_IN = 2.6                    # inner faces of the corridor walls (x = +-2.6)
WW_T = 1.0                    # west wall thickness (window reveals)
EAST_FRONT = 0.28             # depth of the blind-arch layer on the east wall
X_BACK = X_IN + EAST_FRONT    # 2.88: back face of the blind arches
SV_X0, SV_X1 = 3.45, 4.4      # service passage inner faces (0.95 m)
SV_H = 2.5
SV_Y0, SV_Y1 = -6.0, 34.6     # passage from the study portal to the end door bay
Y0, Y1 = 0.0, 36.0
BAY = 4.5
NB = 8
SPRING = 7.0                  # vault springing
VR = X_IN                     # vault radius
WIN_W = 1.6
WIN_Z = (1.3, 4.6)            # sill .. springing of the round head (top 5.4)
FRIEZE_Z = (5.95, 6.45)
CORNICE_Z = 6.75
NICHE_W = 2.1
NICHE_Z = 4.3                 # springing of the blind arches (top 5.35)
HID_BAY = 4                   # bay index of the hidden door (y 18 .. 22.5)
HID_W, HID_H = 1.0, 2.25
DOOR_W, DOOR_H = 3.2, 5.0     # north double doors
END_DOOR_Y = 33.6             # service passage end door (in its east wall)
SVC_PORTAL = (0.5 * (SV_X0 + SV_X1), SV_Y0, 0.0)

PAL = {
    "stone": "#9A9183", "stone_sh": "#24252C", "trim": "#A89F90", "vault": "#8C8476",
    "floor": "#77716A", "panel": "#3A3236", "gold": "#9A7638", "burgundy": "#4E1620", "runner": "#5A1A22",
    "iron": "#1B1C20", "bronze": "#43311F", "wood": "#2B1E17",
    "svc": "#55585A", "svc_sh": "#0D1014", "svc_floor": "#4A4B4C",
}

MOODS = {
    # sun from the west through the windows: travelling +x (east), a little +y, low enough that the
    # stripes cross the floor and climb the east wall
    "day": dict(sun_el=36.0, sun_col=(1.0, 0.88, 0.7), sun_e=5.5, glass=(1.0, 0.92, 0.78), glass_e=4.5,
                out=(1.0, 0.9, 0.75), out_e=3.0, shaft=(0.85, 0.72, 0.52), shaft_a=0.055, world=(0.06, 0.055, 0.05),
                world_e=0.3, fill=0.45, torches=False, leak=(1.0, 0.86, 0.62), hall=(0.35, 0.32, 0.28)),
    "night": dict(sun_el=30.0, sun_col=(0.5, 0.62, 1.0), sun_e=1.6, glass=(0.3, 0.42, 0.75), glass_e=1.2,
                  out=(0.05, 0.08, 0.16), out_e=1.0, shaft=(0.45, 0.56, 0.9), shaft_a=0.03,
                  world=(0.03, 0.03, 0.045), world_e=0.05, fill=0.015, torches=True, leak=(1.0, 0.55, 0.22),
                  hall=(0.03, 0.025, 0.025)),
}


def sun_dir(el):
    return (Vector((1.0, 0.18, 0.0)).normalized() * math.cos(math.radians(el)) +
            Vector((0, 0, -math.sin(math.radians(el)))))


def runner_mat(name):
    """Burgundy runner (UV: u across, v along): two gold border lines and a darker inner band."""
    base = srgb(PAL["runner"])
    m = toon(name, base, srgb("#160506"), hi=srgb("#8A3434"), rim_amt=0.0, paint=0.25, brush=0.12)
    nt, em, col = et._emission_input(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", sp.outputs["X"], 0.5))
    b1 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", du, 0.42), et._math(nt, "LESS_THAN", du, 0.45))
    b2 = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", du, 0.35), et._math(nt, "LESS_THAN", du, 0.365))
    dk = et._math(nt, "MULTIPLY", et._math(nt, "GREATER_THAN", du, 0.365), et._math(nt, "LESS_THAN", du, 0.42))
    out = et._mix(nt, "MULTIPLY", col, (0.55, 0.45, 0.45), dk)
    k = tuple(min(6.0, g / b) for g, b in zip(srgb(PAL["gold"]), base))
    out = et._mix(nt, "MULTIPLY", out, k, et._math(nt, "MAXIMUM", b1, b2))
    nt.links.new(out, em.inputs["Color"])
    return pt.add_weave(m, scale=400.0, amount=0.15) if hasattr(pt, "add_weave") else m


def lantern_horn_mat(name):
    """Horn / smoked-glass lantern panes: warm translucent glow, brightest in the middle (the candle behind),
    darker towards the cage rims; additive, no shadow."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    # object z: the pane runs from about -0.34 to -0.14 below the handle; hot band around the flame
    hz = et._maprange(nt, et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", sp.outputs["Z"], -0.25)), 0.1, 0.0, 0.25, 1.0)
    face = et._maprange(nt, lw.outputs["Facing"], 0.9, 0.2, 0.35, 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 40.0
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    mottle = et._maprange(nt, nz.outputs["Fac"], 0.3, 0.7, 0.75, 1.15)
    k = et._math(nt, "MULTIPLY", et._math(nt, "MULTIPLY", hz, face), mottle)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.2, (0.35, 0.09, 0.02, 1)
    cr.elements[1].position, cr.elements[1].color = 0.95, (1.0, 0.72, 0.36, 1)
    nt.links.new(k, ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 4.0
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _mats(mood):
    P = MOODS[mood]
    M = {}
    sh = srgb(PAL["stone_sh"])
    rim_cool = (0.75, 0.8, 0.9)
    M["stone"] = et.masonry(toon("CR_Stone_Pale", srgb(PAL["stone"]), sh, hi=srgb("#F0DFC2"), rim=rim_cool,
                                 rim_amt=0.08, paint=0.15, brush=0.1),
                            brick_w=1.2, row_h=0.55, mortar=0.009, mortar_col=(0.55, 0.54, 0.55), var=0.12,
                            damp_h=0.01, bump=0.15, streaks=False)
    M["trim"] = et.masonry(toon("CR_Stone_Trim", srgb(PAL["trim"]), sh, hi=srgb("#F4E4C8"), rim=rim_cool,
                                rim_amt=0.1, paint=0.15, brush=0.08),
                           brick_w=1.6, row_h=0.9, mortar=0.005, mortar_col=(0.6, 0.6, 0.6), var=0.06,
                           damp_h=0.01, bump=0.08, streaks=False)
    M["vault"] = et.masonry(toon("CR_Stone_Vault", srgb(PAL["vault"]), sh, rim=rim_cool, rim_amt=0.05, paint=0.18, brush=0.1),
                            brick_w=1.0, row_h=0.5, mortar=0.009, mortar_col=(0.55, 0.54, 0.55), var=0.1,
                            damp_h=0.01, bump=0.1, streaks=False)
    M["floor"] = tr._gloss(tr.floor_slabs(toon("CR_Floor_Pale", srgb(PAL["floor"]), srgb("#15151A"),
                                               hi=srgb("#E6D6BC"), rim_amt=0.0, paint=0.0, brush=0.12),
                                          size=(1.2, 1.2)), amt=0.35, rough=0.08)
    M["panel"] = tr._gloss(toon("CR_Marble_Panel", srgb(PAL["panel"]), srgb("#0C0A0C"), hi=srgb("#8A7A78"),
                                rim_amt=0.1, paint=0.35), amt=0.15, rough=0.12)
    gold = toon("CR_Gold", srgb(PAL["gold"]), (0.05, 0.03, 0.015), hi=(0.95, 0.74, 0.36), rim=(1.0, 0.82, 0.5),
                rim_amt=0.35, paint=0.12)
    M["gold"] = pt.add_spec(gold, color=(1.0, 0.86, 0.55), rough=0.2, lo=0.2, hi=0.35)
    M["mosaic"] = tr.mosaic_band(toon("CR_Mosaic", (0.9, 0.9, 0.9), (0.06, 0.05, 0.05), rim_amt=0.0, paint=0.1),
                                 FRIEZE_Z[0], FRIEZE_Z[1], gold=tuple(c / 0.9 for c in srgb(PAL["gold"])),
                                 ground=tuple(c / 0.9 for c in srgb(PAL["burgundy"])))
    M["runner"] = runner_mat("CR_Runner")
    M["iron"] = pt.add_spec(toon("CR_Iron_Black", srgb(PAL["iron"]), (0.006, 0.006, 0.008), hi=(0.32, 0.32, 0.34),
                                 rim=(0.9, 0.85, 0.8), rim_amt=0.3, paint=0.12), rough=0.35, lo=0.25, hi=0.4,
                            color=(0.75, 0.74, 0.74), amount=0.35)
    M["bronze"] = pt.add_spec(toon("CR_Bronze_Door", srgb(PAL["bronze"]), (0.03, 0.02, 0.012), hi=(0.55, 0.4, 0.22),
                                   rim=(1.0, 0.78, 0.5), rim_amt=0.3, paint=0.25), rough=0.3, lo=0.22, hi=0.38,
                              color=(0.95, 0.75, 0.45), amount=0.6)
    M["wood"] = pt.add_grain(toon("CR_Wood_Dark", srgb(PAL["wood"]), (0.012, 0.008, 0.008), hi=(0.4, 0.28, 0.18),
                                  rim=(0.9, 0.7, 0.5), rim_amt=0.2, paint=0.25), scale=6.0, dark=0.7)
    M["torch_head"] = toon("CR_Torch_Pitch", srgb("#1E1712"), (0.01, 0.008, 0.006), rim_amt=0.1, paint=0.3)
    # service passage: old damp rubble stone, worn wet flags, water-stained timber (shared with study.py)
    M["svc"] = damp_stone("CR_Svc_Stone")
    M["svc_floor"] = damp_stone("CR_Svc_Flags", base="#4E4D49", scale=1.5, floor=True)
    M["svc_wood"] = damp_timber("CR_Svc_Timber", "Z")
    M["svc_wood_h"] = damp_timber("CR_Svc_Timber_Beam", "X")
    M["cobweb"] = cobweb_mat("CR_Cobweb")
    # names passage_dressing() expects
    M["passage"], M["passage_floor"], M["passage_wood_h"] = M["svc"], M["svc_floor"], M["svc_wood_h"]
    M["lantern_horn"] = lantern_horn_mat("CR_Lantern_Horn")
    M["proxy_adrian"] = toon("CR_Proxy_Adrian", srgb("#2A2630"), (0.008, 0.006, 0.01), hi=srgb("#2E2A33"),
                             rim=(1.0, 0.7, 0.45), rim_amt=0.05, paint=0.15)
    # emissive / atmos
    M["glass"] = flat("CR_Window_Glass", P["glass"], P["glass_e"])
    M["outside"] = flat("CR_Outside", P["out"], P["out_e"])
    M["hall"] = flat("CR_Cross_Hall", P["hall"], 1.0)
    M["shaft"] = tr.shaft_mat("CR_Light_Shaft", P["shaft"], P["shaft_a"])
    M["dust"] = flat("CR_Dust", (1.0, 0.9, 0.72), 1.2)
    M["leak"] = flat("CR_Door_Leak", P["leak"], 6.0 if mood == "day" else 3.0)
    M["dark"] = flat("CR_Void", (0.004, 0.004, 0.005))
    M["proxy"] = toon("CR_Proxy_Standin", srgb("#5E6B78"), (0.05, 0.06, 0.08), rim=(0.9, 0.9, 1.0), rim_amt=0.3,
                      paint=0.1)
    M["proxy_hero"] = toon("CR_Proxy_Kaelen", srgb("#5A2A30"), (0.04, 0.01, 0.015), rim=(0.9, 0.9, 1.0),
                           rim_amt=0.4, paint=0.1)
    M["guard_cloak"] = toon("CR_Guard_Cloak", srgb(PAL["burgundy"]), (0.025, 0.006, 0.01), rim_amt=0.2, paint=0.3)
    M["guard_steel"] = pt.add_spec(toon("CR_Guard_Steel", srgb("#2A2C31"), (0.008, 0.008, 0.01),
                                        hi=(0.4, 0.42, 0.46), rim=(0.85, 0.9, 1.0), rim_amt=0.35, paint=0.1),
                                   rough=0.25, lo=0.25, hi=0.4)
    return M


# ----------------------------------------------------------------------------- public corridor
def bay_c(i):
    return Y0 + (i + 0.5) * BAY


def build_public(C, Ca, M):
    st, trim, vault, gold, mos, panel = (Batch() for _ in range(6))
    glass = Batch()
    wins = []
    zt = SPRING + VR + 0.8
    # ---- west wall with one window per bay
    xw = -X_IN - WW_T / 2
    holes = [(bay_c(i) - WIN_W / 2, bay_c(i) + WIN_W / 2, WIN_Z[0], WIN_Z[1] + WIN_W / 2) for i in range(NB)]
    _wall_holes(st, "y", xw, WW_T, (Y0 - 1.0, Y1 + 1.0), zt, holes)
    for i in range(NB):
        yc = bay_c(i)
        _round_head(st, "y", xw, WW_T, yc, WIN_W, WIN_Z[1], n=16)
        trim.box((-X_IN - 0.15, yc, WIN_Z[0] - 0.08), (0.5, WIN_W + 0.4, 0.16), bevel=0.02)         # sill
        tr.sweep_ring(trim, "y", (-X_IN + 0.05, yc), WIN_W / 2, 0.3, 0.12, WIN_Z[1], seg=18)       # arch moulding
        for s in (-1, 1):
            trim.box((-X_IN + 0.05, yc + s * (WIN_W / 2 + 0.15), (WIN_Z[0] + WIN_Z[1]) / 2),
                     (0.12, 0.3, WIN_Z[1] - WIN_Z[0]), bevel=0.015)
        glass.box((-X_IN - WW_T + 0.15, yc, (WIN_Z[0] + WIN_Z[1] + WIN_W / 2) / 2),
                  (0.02, WIN_W, WIN_Z[1] + WIN_W / 2 - WIN_Z[0]))
        wins.append((yc, WIN_Z[0], WIN_Z[1] + WIN_W / 2 * 0.7))
    # leaded cames (a few slim bars that print into the light stripes)
    lat = Batch()
    for i in range(NB):
        yc = bay_c(i)
        xl = -X_IN - WW_T + 0.2
        lat.box((xl, yc, (WIN_Z[0] + WIN_Z[1] + WIN_W / 2) / 2), (0.04, 0.05, WIN_Z[1] + WIN_W / 2 - WIN_Z[0]))
        for z in (WIN_Z[0] + 1.1, WIN_Z[0] + 2.2):
            lat.box((xl, yc, z), (0.04, WIN_W, 0.05))
    lat.finish("Window_Cames", M["iron"], C)
    # ---- east wall: back slab (hidden door hole) + blind-arch front layer
    yb0 = bay_c(HID_BAY)
    xb = X_BACK + (SV_X0 - X_BACK) / 2
    _wall_holes(st, "y", xb, SV_X0 - X_BACK, (Y0 - 1.0, Y1 + 1.0), zt, [(yb0 - HID_W / 2, yb0 + HID_W / 2, 0, HID_H)])
    xf = X_IN + EAST_FRONT / 2
    nholes = [(bay_c(i) - NICHE_W / 2, bay_c(i) + NICHE_W / 2, 0.0, NICHE_Z + NICHE_W / 2) for i in range(NB)]
    _wall_holes(st, "y", xf, EAST_FRONT, (Y0 - 1.0, Y1 + 1.0), zt, nholes)
    for i in range(NB):
        yc = bay_c(i)
        _round_head(st, "y", xf, EAST_FRONT, yc, NICHE_W, NICHE_Z, n=16)
        tr.sweep_ring(trim, "y", (X_IN - 0.04, yc), NICHE_W / 2, 0.28, 0.1, NICHE_Z, seg=20)
        for s in (-1, 1):
            trim.box((X_IN - 0.04, yc + s * (NICHE_W / 2 + 0.14), NICHE_Z / 2), (0.1, 0.28, NICHE_Z), bevel=0.015)
        # dark marble panel framed in gold inside the niche (the hidden-door bay: the panel IS the door)
        if i != HID_BAY:
            panel.box((X_BACK - 0.02, yc, 0.4 + 1.6), (0.04, NICHE_W - 0.5, 3.2))
        else:       # the fixed parts of the panel around the hidden door (the door carries the rest)
            panel.box((X_BACK - 0.02, yc, (HID_H + 3.6) / 2), (0.04, NICHE_W - 0.5, 3.6 - HID_H))
            for s in (-1, 1):
                ww = (NICHE_W - 0.5 - HID_W) / 2
                panel.box((X_BACK - 0.02, yc + s * (HID_W / 2 + ww / 2), (0.4 + HID_H) / 2), (0.04, ww, HID_H - 0.4))
        gold.box((X_BACK - 0.05, yc, 3.65), (0.03, NICHE_W - 0.44, 0.03))
        gold.box((X_BACK - 0.05, yc, 0.37), (0.03, NICHE_W - 0.44, 0.03))
        for s in (-1, 1):
            gold.box((X_BACK - 0.05, yc + s * (NICHE_W / 2 - 0.235), 2.01), (0.03, 0.03, 3.25))
        trim.box((X_BACK - 0.12, yc, 0.15), (0.24, NICHE_W, 0.3), bevel=0.02)                    # plinth step
    # ---- pilasters at every bay boundary on both walls (gold necking band under a block capital)
    for k in range(NB + 1):
        y = Y0 + k * BAY
        for s in (-1, 1):
            xp = s * (X_IN - 0.12)
            trim.box((xp, y, 0.25), (0.42, 0.95, 0.5), bevel=0.03)
            trim.box((xp, y, (FRIEZE_Z[0]) / 2), (0.24, 0.75, FRIEZE_Z[0]))
            gold.box((xp + s * 0.0, y, FRIEZE_Z[0] - 0.55), (0.27, 0.78, 0.06))
            trim.box((xp, y, FRIEZE_Z[0] - 0.3), (0.34, 0.9, 0.36), bevel=0.03)
    # ---- frieze, cornice, vault
    for s in (-1, 1):
        mos.box((s * (X_IN - 0.02), (Y0 + Y1) / 2, sum(FRIEZE_Z) / 2), (0.06, Y1 - Y0, FRIEZE_Z[1] - FRIEZE_Z[0]))
        trim.box((s * (X_IN - 0.05), (Y0 + Y1) / 2, FRIEZE_Z[0] - 0.06), (0.16, Y1 - Y0, 0.12), bevel=0.02)
        trim.box((s * (X_IN - 0.06), (Y0 + Y1) / 2, FRIEZE_Z[1] + 0.06), (0.18, Y1 - Y0, 0.12), bevel=0.02)
        trim.box((s * (X_IN - 0.1), (Y0 + Y1) / 2, CORNICE_Z), (0.3, Y1 - Y0, 0.3), bevel=0.04)
        gold.box((s * (X_IN - 0.255), (Y0 + Y1) / 2, CORNICE_Z - 0.17), (0.02, Y1 - Y0, 0.03))
        st.box((s * (X_IN + 0.3), (Y0 + Y1) / 2, (FRIEZE_Z[1] + SPRING) / 2 + 0.3), (0.6, Y1 - Y0 + 2,
                                                                                    SPRING - FRIEZE_Z[1] + 0.6))
    nseg = 28
    vb = vault.bm
    rows = []
    for yv in (Y0 - 0.5, Y1 + 0.5):
        row = [vb.verts.new((VR * math.cos(math.pi * i / nseg), yv, SPRING + VR * math.sin(math.pi * i / nseg)))
               for i in range(nseg + 1)]
        rows.append(row)
    for i in range(nseg):
        vb.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    vault.box((0, (Y0 + Y1) / 2, SPRING + VR + 0.5), (2 * X_IN + 2.0, Y1 - Y0 + 3, 0.8))
    for k in range(NB + 1):
        y = Y0 + k * BAY
        tr.sweep_ring(trim, "x", (0, y), VR - 0.32, 0.36, 0.75, SPRING, seg=36)
    # ---- end walls: north with the great doorway, south with an open arch to the cross hall
    for yy, w, h, sgn in ((Y1, DOOR_W, DOOR_H, 1), (Y0, 3.6, 5.6, -1)):
        yc = yy + sgn * 0.6
        for s in (-1, 1):
            ww = X_IN + 0.5 - w / 2
            st.box((s * (w / 2 + ww / 2), yc, zt / 2), (ww, 1.2, zt))
        st.box((0, yc, (h + w / 2 + zt) / 2), (w + 0.1, 1.2, zt - h - w / 2))
        _round_head(st, "x", yc, 1.2, 0.0, w, h, n=18)
        tr.sweep_ring(trim, "x", (0, yy + sgn * 0.02), w / 2, 0.4, 0.14, h, seg=24)
        for s in (-1, 1):
            trim.box((s * (w / 2 + 0.2), yy + sgn * 0.02, h / 2), (0.4, 0.14, h), bevel=0.02)
        gold.box((0, yy + sgn * 0.06, h + w / 2 + 0.55), (1.6, 0.03, 0.06))
    # the dim cross hall beyond the south arch (a floor and a flat back card)
    fl2 = Batch()
    fl2.box((0, Y0 - 3.0, -0.1), (2 * X_IN + 1.0, 5.0, 0.2))      # narrow: must not reach the service passage
    fl2.finish("Cross_Hall_Floor", M["floor"], C)
    hall = et.uv_plane("Cross_Hall_Back", Ca, M["hall"], (0, Y0 - 5.0, 3.5), (2 * X_IN + 1.0, 7), rot=(90, 0, 0))
    hall.visible_shadow = False
    # ---- floor + runner + gold fillets
    fl = Batch()
    fl.box((0, (Y0 + Y1) / 2, -0.15), (2 * X_IN + 2, Y1 - Y0 + 2, 0.3))
    fl.finish("Corridor_Floor", M["floor"], C)
    run = et.uv_plane("Corridor_Runner", C, M["runner"], (0, (Y0 + Y1) / 2 - 0.4, 0.008), (1.9, Y1 - Y0 - 2.4),
                      rot=(0, 0, 0))
    st.finish("Corridor_Walls", M["stone"], C)
    trim.finish("Corridor_Trim", M["trim"], C)
    vault.finish("Corridor_Vault", M["vault"], C)
    gold.finish("Corridor_Gold", M["gold"], C)
    mos.finish("Corridor_Mosaic", M["mosaic"], C)
    panel.finish("Corridor_Marble_Panels", M["panel"], C)
    g = glass.finish("Corridor_Windows", M["glass"], Ca)
    g.visible_shadow = False
    out = et.uv_plane("Outside_Sky", Ca, M["outside"], (-X_IN - WW_T - 4.0, (Y0 + Y1) / 2, 4.0), (Y1 - Y0 + 20, 14),
                      rot=(90, 0, -90))
    out.visible_shadow = False
    return wins, run


def build_torches(C, Ca, M, lit):
    """Iron torch brackets on the east pilasters (k = 1..NB-1). Lit at night: a painted, animated fire
    (lib/fx_fire torch) on every pitch head + flicker lights on the even torches; cold black pitch by day."""
    ir, hd = Batch(), Batch()
    lights = []
    x = X_IN - 0.24
    for k in range(1, NB):
        y = Y0 + k * BAY
        z = 2.75
        ir.box((x - 0.04, y, z - 0.25), (0.06, 0.16, 0.5))                       # wall plate
        ir.box((x - 0.18, y, z - 0.32), (0.3, 0.03, 0.03), rot=(0, -35, 0))     # stay
        ir.cyl((x - 0.3, y, z - 0.05), 0.07, 0.05, seg=10)                       # ring
        ir.cyl((x - 0.32, y, z - 0.2), 0.03, 0.55, rot=(0, -14, 0), seg=8)       # torch shaft
        hd.cyl((x - 0.28, y, z + 0.1), 0.06, 0.2, r2=0.075, seg=10)              # pitch head
        if lit:
            fx_fire.make_flame(f"Torch_Flame_{k}", (x - 0.28, y, z + 0.19), kind="torch", size=0.36, seed=k * 13,
                               light=False, coll=Ca, embers=5)
            if k % 2 == 0:          # k = 2, 4, 6: far enough from the doors that no hard pool lands on them
                lights.append((x - 0.6, y, z + 0.45, k))
    ir.finish("Torch_Brackets", M["iron"], C)
    hd.finish("Torch_Heads", M["torch_head"], C)
    return lights


def build_doors(C, M):
    """North double doors (bronze-clad, gold studs), each leaf on a hinge empty at its jamb; open into the
    corridor (Corr_Door_Hinge_L +90, _R -90). Each leaf: a raised frame (stiles + rails), three moulded
    panels (the middle one carries a gold roundel), studs, an iron strap hinge pair, a dark kick plate and a
    gold ring pull; a bronze astragal on the meeting stile. Above the leaves the lunette is closed by a stone
    tympanum carrying the house sun in gilt relief (so the doorway reads as a whole, not a slab under a void)."""
    out = {}
    lw = DOOR_W / 2
    for s, tag in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new(f"Corr_Door_Hinge_{tag}", None)
        piv.empty_display_type = "SINGLE_ARROW"
        piv.location = (s * lw, Y1 + 0.25, 0.0)
        piv["open_deg"] = 90.0 * s
        C.objects.link(piv)
        b, g, ir = Batch(), Batch(), Batch()
        d = -s
        cx = d * lw / 2
        b.box((cx, 0, DOOR_H / 2), (lw - 0.02, 0.16, DOOR_H))                       # core leaf
        # raised frame: outer stiles, rails
        fw = 0.2
        for yy in (d * 0.12, d * (lw - 0.12)):
            b.box((yy, -0.095, DOOR_H / 2), (fw, 0.04, DOOR_H - 0.05), bevel=0.012)
        rails = (0.12, 0.62, 2.35, 3.55, DOOR_H - 0.14)
        for z in rails:
            b.box((cx, -0.095, z), (lw - 0.1, 0.04, 0.2 if z not in (0.12,) else 0.24), bevel=0.012)
        # three panels between the rails (bottom kick panel, tall middle, upper), each with a raised field
        # inside a sunk moulding + a gold fillet
        for (z0, z1) in ((0.72, 2.25), (2.45, 3.45), (3.65, DOOR_H - 0.24)):
            zc, hh = (z0 + z1) / 2, z1 - z0
            b.box((cx, -0.1, zc), (lw - 0.62, 0.03, hh - 0.18), bevel=0.02)          # raised field
            for zz in (z0 + 0.03, z1 - 0.03):
                g.box((cx, -0.088, zz), (lw - 0.46, 0.012, 0.022))
            for yy in (cx - (lw - 0.46) / 2, cx + (lw - 0.46) / 2):
                g.box((yy, -0.088, zc), (0.022, 0.012, hh - 0.04))
            for k in range(4):                                                         # studs on the rails
                yy = d * (0.32 + k * (lw - 0.64) / 3)
                g.sphere((yy, -0.125, z0 - 0.1), 0.028, seg=6, rings=4)
        g.cyl((cx, -0.125, 2.95), 0.2, 0.025, rot=(90, 0, 0), seg=20)                # roundel on the middle panel
        g.cyl((cx, -0.14, 2.95), 0.09, 0.02, rot=(90, 0, 0), seg=16)
        # dark bronze kick plate + iron strap hinges reaching across the leaf from the hinge side
        ir.box((cx, -0.09, 0.3), (lw - 0.1, 0.03, 0.36), bevel=0.01)
        for z in (0.95, DOOR_H - 0.9):
            ir.box((d * (lw * 0.38), -0.125, z), (lw * 0.72, 0.02, 0.06), bevel=0.006)
            ir.cyl((d * 0.04, -0.06, z), 0.05, 0.3, seg=10)                          # pintle knuckle
            for k in range(3):
                ir.sphere((d * (0.15 + k * 0.4), -0.14, z), 0.022, seg=6, rings=4)
        # ring pull on a gold boss near the meeting stile
        g.cyl((d * (lw - 0.32), -0.13, 1.95), 0.1, 0.03, rot=(90, 0, 0), seg=14)
        ir.cyl((d * (lw - 0.32), -0.16, 1.82), 0.09, 0.018, rot=(90, 0, 0), seg=16, r2=0.09)
        if s < 0:      # astragal (cover strip) on the left leaf's meeting edge
            g.box((d * (lw - 0.01), -0.1, DOOR_H / 2), (0.07, 0.05, DOOR_H - 0.1), bevel=0.01)
        o1 = b.finish(f"Corr_Door_Leaf_{tag}", M["bronze"], C)
        o2 = g.finish(f"Corr_Door_Gold_{tag}", M["gold"], C)
        o3 = ir.finish(f"Corr_Door_Iron_{tag}", M["iron"], C)
        for o in (o1, o2, o3):
            o.parent = piv
        out[f"door_{tag}"] = piv
    # tympanum in the round head over the leaves: stone half-disc + gilt house sun (disc, ring, rays) + a
    # moulded transom beam
    ty, tm, tg = Batch(), Batch(), Batch()
    r = DOOR_W / 2
    yt = Y1 + 0.32
    n = 24
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        ty.bm.faces.new([ty.bm.verts.new(v) for v in ((0, yt, DOOR_H), (r * math.cos(a0), yt, DOOR_H + r * math.sin(a0)),
                                                       (r * math.cos(a1), yt, DOOR_H + r * math.sin(a1)))])
    tm.box((0, Y1 + 0.2, DOOR_H + 0.07), (DOOR_W + 0.1, 0.3, 0.16), bevel=0.02)
    zc = DOOR_H + 0.62
    tg.cyl((0, yt - 0.03, zc), 0.34, 0.05, rot=(90, 0, 0), seg=28)
    tg.cyl((0, yt - 0.05, zc), 0.2, 0.05, rot=(90, 0, 0), seg=24)
    for i in range(11):
        a = math.pi * (i + 0.5) / 11
        rr = 0.62 if i % 2 == 0 else 0.5
        tg.box((math.cos(a) * (0.36 + rr / 2), yt - 0.02, zc + math.sin(a) * (0.36 + rr / 2)), (rr, 0.03, 0.05),
               rot=(0, -math.degrees(a), 0))
    o = ty.finish("Door_Tympanum", M["trim"], C)
    tm.finish("Door_Transom", M["trim"], C)
    tg.finish("Door_Tympanum_Sun", M["gold"], C)
    # dark beyond the doors
    dk = Batch()
    dk.box((0, Y1 + 3.0, 3.0), (6, 0.1, 6))
    dk.finish("Beyond_Doors_Dark", M["dark"], C)
    return out


def build_hidden_door(C, Ca, M, mood):
    """The panel of the hidden-door bay is a real door: a stone-and-marble slab 1.0 x 2.25 in the back of the
    blind arch, hinged on its north edge, swinging into the service passage (open_deg +80, i.e. towards +x).
    Light from the corridor leaks around its edges into the passage (emissive slivers + a spy slit)."""
    yc = bay_c(HID_BAY)
    piv = bpy.data.objects.new("Corr_Hidden_Door_Hinge", None)
    piv.empty_display_type = "SINGLE_ARROW"
    piv.empty_display_size = 0.4
    piv.location = (SV_X0 - 0.02, yc + HID_W / 2 - 0.02, 0.0)
    piv["open_deg"] = 80.0
    C.objects.link(piv)
    b, p, g = Batch(), Batch(), Batch()
    t = SV_X0 - X_BACK - 0.04
    # slab (local: hinge at origin, leaf runs -y, thickness towards -x)
    b.box((-t / 2, -(HID_W - 0.04) / 2, HID_H / 2), (t, HID_W - 0.04, HID_H - 0.01))
    # corridor face: the marble panel + the gold frame of the niche continue across it (disguise)
    p.box((-t - 0.02, -(HID_W - 0.04) / 2, (0.4 + HID_H) / 2), (0.04, HID_W - 0.04, HID_H - 0.4))
    # passage face: timber battens + an iron latch
    w = Batch()
    for z in (0.35, 1.15, 1.95):
        w.box((0.025, -(HID_W - 0.04) / 2, z), (0.05, HID_W - 0.1, 0.12), bevel=0.01)
    w.box((0.025, -(HID_W - 0.04) / 2, HID_H / 2), (0.05, 0.12, HID_H - 0.2), rot=(28, 0, 0))
    ir = Batch()
    ir.box((0.06, -(HID_W - 0.12), 1.05), (0.03, 0.18, 0.04))
    ir.cyl((0.07, -(HID_W - 0.2), 1.05), 0.03, 0.03, rot=(0, 90, 0), seg=8)
    objs = [b.finish("Hidden_Door_Slab", M["stone"], C), p.finish("Hidden_Door_Marble", M["panel"], C),
            w.finish("Hidden_Door_Battens", M["svc_wood"], C), ir.finish("Hidden_Door_Latch", M["iron"], C)]
    for o in objs:
        o.parent = piv
    # leak slivers around the closed door on the passage side + a spy slit at eye height
    lk = Batch()
    xl = SV_X0 + 0.003
    lk.box((xl, yc, HID_H + 0.015), (0.006, HID_W + 0.03, 0.03))
    for s in (-1, 1):
        lk.box((xl, yc + s * (HID_W / 2 + 0.008), HID_H / 2), (0.006, 0.028, HID_H))
    lk.box((xl, yc + HID_W / 2 + 0.55, 1.62), (0.006, 0.22, 0.04))
    o = lk.finish("Hidden_Door_Leak", M["leak"], Ca)
    o.visible_shadow = False
    # the spy slit cut through the wall (dark recess around the slit on the passage side)
    return piv


# ----------------------------------------------------------------------------- service passage
def build_service(C, Ca, M):
    sv, fl, wd, ir = Batch(), Batch(), Batch(), Batch()
    yA, yB = SV_Y0, SV_Y1
    L = yB - yA
    yc = (yA + yB) / 2
    # west lining (own damp stone face) with the hidden-door hole
    hid = bay_c(HID_BAY)
    _wall_holes(sv, "y", SV_X0 + 0.025 - 0.05, 0.1, (yA, yB), SV_H + 0.3,
                [(hid - HID_W / 2, hid + HID_W / 2, 0, HID_H)])
    # spy slit: a dark slot box in the lining
    # south of the corridor the passage needs its own west wall
    sv.box((SV_X0 - 0.3, (yA + Y0 - 0.9) / 2, (SV_H + 0.3) / 2), (0.5, Y0 - 0.9 - yA, SV_H + 0.3))
    # east wall with the end door hole
    xe = SV_X1 + 0.25
    _wall_holes(sv, "y", xe, 0.5, (yA, yB + 0.5), SV_H + 0.3, [(END_DOOR_Y - 0.45, END_DOOR_Y + 0.45, 0, 1.95)])
    # north end wall, ceiling slab
    sv.box(((SV_X0 + SV_X1) / 2, yB + 0.25, (SV_H + 0.3) / 2), (SV_X1 - SV_X0 + 0.6, 0.5, SV_H + 0.3))
    sv.box(((SV_X0 + SV_X1) / 2, yc, SV_H + 0.15), (SV_X1 - SV_X0 + 0.6, L + 0.6, 0.3))
    # irregular projecting stones (break the straight walls, catch the lantern light)
    rnd = random.Random(21)
    for _ in range(46):
        y = rnd.uniform(yA + 0.5, yB - 0.5)
        if abs(y - hid) < 0.9 or abs(y - END_DOOR_Y) < 0.8:
            continue
        side = rnd.choice((-1, 1))
        z = rnd.uniform(0.2, SV_H - 0.3)
        x = (SV_X0 + 0.02) if side < 0 else (SV_X1 - 0.02)
        sv.box((x, y, z), (0.08, rnd.uniform(0.3, 0.6), rnd.uniform(0.18, 0.3)), rot=(rnd.uniform(-3, 3), 0, 0),
               bevel=0.02)
    # flagstone floor
    fl.box(((SV_X0 + SV_X1) / 2, yc, -0.1), (SV_X1 - SV_X0 + 0.4, L + 0.6, 0.2))
    # timber props: two posts + a lintel every ~2.6 m (not at the doors), a little out of true, packing
    # wedges over the lintels, every other frame braced with a diagonal strut; a crude plank ceiling run
    # between some of them (old repair work)
    wh = Batch()
    posts = []
    y = yA + 1.2
    k = 0
    while y < yB - 0.4:
        if abs(y - hid) > 0.8 and abs(y - END_DOOR_Y) > 0.7:
            posts.append(y)
            wh.box(((SV_X0 + SV_X1) / 2, y, SV_H - 0.1), (SV_X1 - SV_X0 + 0.04, 0.18, 0.2), bevel=0.015,
                   rot=(0, rnd.uniform(-1.5, 1.5), 0))
            wh.box(((SV_X0 + SV_X1) / 2 + rnd.uniform(-0.2, 0.2), y, SV_H - 0.01), (0.22, 0.15, 0.03),
                   rot=(0, 3, 0))
            for s in (-1, 1):
                wd.box(((SV_X0 + SV_X1) / 2 + s * (SV_X1 - SV_X0) / 2 - s * 0.07, y, (SV_H - 0.2) / 2),
                       (0.13, 0.15, SV_H - 0.2), bevel=0.015, rot=(rnd.uniform(-1.2, 1.2), rnd.uniform(-1, 1), 0))
            if k % 2 == 1:
                s = rnd.choice((-1, 1))
                xs = (SV_X0 + SV_X1) / 2 + s * ((SV_X1 - SV_X0) / 2 - 0.07)
                wd.box((xs, y - 0.38, SV_H - 0.62), (0.08, 0.09, 1.0), rot=(-40, 0, 0), bevel=0.01)
            if k % 3 == 0:
                for j in range(4):
                    wh.box(((SV_X0 + SV_X1) / 2, y + 0.3 + j * 0.42, SV_H - 0.04),
                           (SV_X1 - SV_X0, 0.38, 0.04), rot=(rnd.uniform(-1, 1), 0, 0))
            k += 1
        y += 2.6
    # an old bucket and a rope coil in a corner, iron hooks
    wd.cyl((SV_X1 - 0.18, hid - 2.4, 0.16), 0.14, 0.32, r2=0.12, seg=12)
    ir.cyl((SV_X1 - 0.18, hid - 2.4, 0.3), 0.15, 0.025, seg=12)
    for yy in (hid - 5.0, hid + 6.0):
        ir.box((SV_X1 - 0.03, yy, 1.85), (0.06, 0.02, 0.02))
        ir.box((SV_X1 - 0.07, yy, 1.8), (0.02, 0.02, 0.1))
    # an old broom against the wall + a few sacks of rubble (someone once meant to clear this)
    wd.cyl((SV_X0 + 0.12, hid - 3.6, 0.75), 0.016, 1.5, rot=(8, 0, 0), seg=6)
    wd.cyl((SV_X0 + 0.12, hid - 3.7, 0.12), 0.07, 0.24, r2=0.04, rot=(8, 0, 0), seg=8)
    sk = Batch()
    for j, yy in enumerate((yA + 2.6, yA + 2.9, END_DOOR_Y - 2.2)):
        sk.sphere((SV_X1 - 0.2, yy, 0.16), 0.2, scale=(0.9, 1.0, 0.75), seg=10, rings=6)
    sk.finish("Svc_Sacks", M["svc_wood_h"], C)
    sv.finish("Svc_Stone", M["svc"], C)
    fl.finish("Svc_Floor", M["svc_floor"], C)
    wd.finish("Svc_Timber", M["svc_wood"], C)
    wh.finish("Svc_Timber_Beams", M["svc_wood_h"], C)
    ir.finish("Svc_Iron", M["iron"], C)
    passage_dressing(C, Ca, M, random.Random(31), (SV_X0, SV_X1), yA, yB, lambda y: 0.0, lambda y: SV_H, posts,
                     "X", "Svc", skip=((hid - HID_W / 2, hid + HID_W / 2), (END_DOOR_Y - 0.45, END_DOOR_Y + 0.45)))
    # end door (low, planked) into the bedchamber, opens outwards (+x): Svc_End_Door_Hinge
    piv = bpy.data.objects.new("Svc_End_Door_Hinge", None)
    piv.empty_display_type = "SINGLE_ARROW"
    piv.empty_display_size = 0.3
    piv.location = (SV_X1 + 0.08, END_DOOR_Y - 0.43, 0.0)
    piv["open_deg"] = -95.0
    C.objects.link(piv)
    b, i2 = Batch(), Batch()
    for k in range(4):
        b.box((0, 0.11 + k * 0.215, 0.97), (0.06, 0.205, 1.94), bevel=0.005)
    for z in (0.35, 1.55):
        i2.box((-0.035, 0.4, z), (0.012, 0.75, 0.06))
    i2.cyl((-0.05, 0.72, 1.0), 0.04, 0.012, rot=(0, 90, 0), seg=10)
    for o in (b.finish("Svc_End_Door", M["svc_wood"], C), i2.finish("Svc_End_Door_Iron", M["iron"], C)):
        o.parent = piv
    # behind the end door: the bedchamber's dark (a curtain-coloured void)
    d = Batch()
    d.box((SV_X1 + 1.2, END_DOOR_Y, 1.0), (0.1, 1.4, 2.2))
    d.finish("Svc_Beyond_End", M["dark"], C)
    # south end: the darkness towards the study (aligned in a combined scene, a void card otherwise)
    d2 = Batch()
    d2.box(((SV_X0 + SV_X1) / 2, SV_Y0 - 2.0, 1.2), (1.4, 0.1, 2.6))
    d2.finish("Svc_Toward_Study_Dark", M["dark"], C)
    return piv


def build_lantern(C, Ca, Cl, M, loc):
    """Carried lantern: empty SVC_Lantern (animate / parent to a hand), iron cage (top cap, ring, four corner
    bars, base) around glowing horn panes with a painted candle flame (lib/fx_fire) inside, and a warm
    flickering, gently swaying point light with shadows (the cage bars and the props throw moving shadows,
    the light falls off deep into the passage). All children of the empty. loc = the handle's position."""
    e = bpy.data.objects.new("SVC_Lantern", None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.12
    e.location = loc
    C.objects.link(e)
    ir, gl = Batch(), Batch()
    ir.cyl((0, 0, -0.03), 0.035, 0.012, rot=(90, 0, 0), seg=12, r2=0.035)       # handle ring
    ir.cyl((0, 0, -0.08), 0.06, 0.04, r2=0.03, seg=8)                            # cap
    ir.cyl((0, 0, -0.12), 0.075, 0.025, seg=8)
    for a in range(4):
        ang = math.radians(45 + a * 90)
        ir.box((0.07 * math.cos(ang), 0.07 * math.sin(ang), -0.24), (0.012, 0.012, 0.22))
    for z in (-0.19, -0.29):                                                     # thin cross straps
        for a in range(4):
            ang = math.radians(a * 90)
            ir.box((0.064 * math.cos(ang), 0.064 * math.sin(ang), z), (0.006 + 0.09 * abs(math.sin(ang)),
                                                                        0.006 + 0.09 * abs(math.cos(ang)), 0.008))
    ir.cyl((0, 0, -0.36), 0.08, 0.03, seg=8)
    ir.cyl((0, 0, -0.33), 0.018, 0.04, seg=8)                                    # candle cup
    gl.cyl((0, 0, -0.24), 0.062, 0.2, seg=12)
    o1 = ir.finish("Lantern_Iron", M["iron"], C)
    o2 = gl.finish("Lantern_Glow", M["lantern_horn"], Ca)
    o2.visible_shadow = False
    for o in (o1, o2):
        o.parent = e
        o.location = (0, 0, 0)
    fl = fx_fire.make_flame("Lantern_Flame", (0, 0, -0.31), kind="candle", size=0.07, seed=5, light=False,
                            coll=Ca, embers=0)["flame"]
    fl.parent = e
    fl.location = (0, 0, -0.31)
    # (radius ~ the horn pane: a softer source than a bare 5 cm point)
    li = fx_fire.fire_light("Lantern_Light", Cl, (0, 0, 0), 75, color=(1.0, 0.56, 0.24), radius=0.13, seed=9,
                            amount=0.2, shadow=True, jitter=0.015)
    li.parent = e
    # the jitter keyframes were written at the world origin: re-key the rest position under the empty
    for fc in fx_fire._fcurves(li):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.co.y = (0.0, 0.0, -0.25)[fc.array_index]
                kp.handle_left.y = kp.handle_right.y = kp.co.y
    li.location = (0, 0, -0.25)
    li.data.specular_factor = 0.6
    return e


def build_shafts(Ca, M, wins, d, density=1.0):
    """Crossed transparent cards per west window swept along the sun direction to the floor/east wall."""
    vs, fs, uvs, amts = [], [], [], []
    rnd = random.Random(3)
    dust = Batch()
    xf = -X_IN
    for (yc, z0, z1) in wins:
        amt = rnd.choice((0.6, 0.8, 1.0, 1.0)) * density
        w = WIN_W
        corners = [Vector((xf, yc - w / 2, z0)), Vector((xf, yc + w / 2, z0)),
                   Vector((xf, yc + w / 2, z1)), Vector((xf, yc - w / 2, z1))]

        def end(c):
            tf = c.z / -d.z                       # to the floor
            tw = (X_IN - c.x) / d.x               # to the east wall
            return c + d * min(tf, tw)
        ends = [end(c) for c in corners]
        for (a, b) in ((0, 2), (1, 3)):
            base = len(vs)
            vs += [corners[a], corners[b], ends[b], ends[a]]
            fs.append((base, base + 1, base + 2, base + 3))
            uvs.append(((0, 0), (1, 0), (1, 1), (0, 1)))
            amts.append(amt)
        for _ in range(int(30 * amt)):
            p = corners[0].lerp(corners[1], rnd.random()) + (corners[3] - corners[0]) * rnd.random()
            p = p + d * ((p.z / -d.z) * rnd.uniform(0.05, 0.9))
            if any((p - Vector(c[1])).length < 2.5 for c in CAM_SPECS.values()):
                continue                    # a mote right in front of a lens renders as a huge blurred disc
            dust.sphere(tuple(p), rnd.uniform(0.005, 0.011), seg=4, rings=3)
    me = bpy.data.meshes.new("Light_Shafts")
    me.from_pydata([tuple(v) for v in vs], [], fs)
    uvl = me.uv_layers.new()
    for p, u in zip(me.polygons, uvs):
        for k, li in enumerate(p.loop_indices):
            uvl.data[li].uv = u[k]
    att = me.attributes.new("amt", "FLOAT", "FACE")
    att.data.foreach_set("value", amts)
    me.materials.append(M["shaft"])
    o = bpy.data.objects.new("Light_Shafts", me)
    Ca.objects.link(o)
    o.visible_shadow = False
    du = dust.finish("Dust_Motes", M["dust"], Ca)
    du.visible_shadow = False
    return o, du


def smoke_mat(name, color, alpha, scale=0.45, strength=0.6):
    """Smoke layer: blended emission whose alpha is torn into billows by world-space noise (each stacked
    layer samples a different slice, so the stack reads as volume, not as a flat ceiling), soft at the
    card's edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 0.6, scale * 3.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Detail"].default_value = 2.5
    nz.inputs["Roughness"].default_value = 0.5
    nz.inputs["Distortion"].default_value = 0.5
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    a = et._maprange(nt, nz.outputs["Fac"], 0.38, 0.72, 0.0, alpha)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    du = et._math(nt, "ABSOLUTE", et._math(nt, "SUBTRACT", sp.outputs["X"], 0.5))
    a = et._math(nt, "MULTIPLY", a, et._maprange(nt, du, 0.5, 0.3, 0.0, 1.0))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, mix.inputs[0])
    nt.links.new(trn.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    et._blended(m)
    return m


def build_smoke(Ca):
    """Optional (scene 10): smoke banked up under the vault: five stacked layers of torn, billowing alpha (it
    reads as a thick, uneven ceiling of smoke with depth). No floor layer: a horizontal card below head
    height shows as a flat plane cutting the room from every camera."""
    hi = smoke_mat("CR_Smoke", (0.62, 0.59, 0.55), 0.3, scale=0.16, strength=0.9)
    objs = []
    for i, z in enumerate((8.3, 7.8, 7.3, 6.8, 6.3)):
        o = et.uv_plane(f"Smoke_Layer_{i}", Ca, hi, (0.0, (Y0 + Y1) / 2, z), (2 * X_IN, Y1 - Y0), rot=(0, 0, 0))
        o.visible_shadow = False
        objs.append(o)
    return objs


# ----------------------------------------------------------------------------- marks, proxies, lights, cams
def build_marks(Cm):
    def mk(name, loc, rot_z=0.0, kind="ARROWS", size=0.4):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = loc
        e.rotation_euler = (0, 0, math.radians(rot_z))
        Cm.objects.link(e)
        return e
    hid = bay_c(HID_BAY)
    m = {}
    sx = (SV_X0 + SV_X1) / 2
    # rot 180 -> faces +y (north); 0 -> faces -y; 90 -> +x; -90 -> -x
    m["PUB_RUN_START"] = mk("PUB_RUN_START", (0.3, Y0 + 1.5, 0), 180)
    m["PUB_RUN_END"] = mk("PUB_RUN_END", (0.0, Y1 - 2.0, 0), 180)
    m["PUB_FLEE_START"] = mk("PUB_FLEE_START", (-1.3, Y1 - 6.0, 0), 0)
    m["PUB_FLEE_END"] = mk("PUB_FLEE_END", (-1.0, Y0 + 1.0, 0), 0)
    m["PUB_GUARD_L"] = mk("PUB_GUARD_L", (-2.0, Y1 - 1.2, 0), 90)
    m["PUB_GUARD_R"] = mk("PUB_GUARD_R", (2.0, Y1 - 1.2, 0), -90)
    m["PUB_HIDDEN_DOOR"] = mk("PUB_HIDDEN_DOOR", (X_IN - 0.6, hid, 0), 90)
    m["SVC_PORTAL"] = mk("SVC_PORTAL", SVC_PORTAL, 0, "ARROWS", 0.6)      # local +Y = into the passage
    m["SVC_WALK_START"] = mk("SVC_WALK_START", (sx, SV_Y0 + 0.6, 0), 180)
    m["SVC_WALK_END"] = mk("SVC_WALK_END", (sx, hid - 1.0, 0), 180)
    m["SVC_SPY"] = mk("SVC_SPY", (sx, hid + HID_W / 2 + 0.55, 0), -90)   # eye to the slit
    m["SVC_DOOR_START"] = mk("SVC_DOOR_START", (sx, hid + 1.2, 0), 180)
    m["SVC_DOOR_END"] = mk("SVC_DOOR_END", (sx - 0.05, END_DOOR_Y, 0), 90)
    m["SVC_END_DOOR"] = mk("SVC_END_DOOR", (SV_X1, END_DOOR_Y, 0), 90, "PLAIN_AXES", 0.3)
    return m


def build_proxies(Cp, M, marks, mood):
    hero, other, cloak, steel = Batch(), Batch(), Batch(), Batch()
    # Kaelen mid-run, leaning forward, on the runner
    hero.cyl((0.2, 11.0, 0.95), 0.21, 1.4, rot=(-12, 0, 0), seg=12)
    hero.sphere((0.2, 11.2, 1.72), 0.12, scale=(1, 1.05, 1.2), seg=10, rings=6)
    # servants fleeing (1.75) along the west side
    for y in (21.0, 23.2, 26.0):
        tr._capsule(other, -1.75 + (y % 2) * 0.3, y, 0.0, 1.72, 0.2)
    # Adrian in the passage, lantern in front
    sx = (SV_X0 + SV_X1) / 2
    adr = Batch()
    tr._capsule(adr, sx - 0.05, 15.55, 0.0, 1.78, 0.2)
    adr.finish("Standin_Adrian_178_Svc", M["proxy_adrian"], Cp, smooth=True)
    # two guards at the doors
    for nm in ("PUB_GUARD_L", "PUB_GUARD_R"):
        x, y, _ = marks[nm].location
        cloak.cyl((x, y, 0.75), 0.3, 1.5, r2=0.22, seg=10)
        tr._capsule(steel, x, y, 0.9, 0.75, 0.21)
        steel.sphere((x, y, 1.72), 0.15, scale=(1, 1, 0.95), seg=10, rings=6)
        sp = 0.35 if x < 0 else -0.35
        steel.cyl((x + sp, y, 1.3), 0.022, 2.6, seg=6)
        steel.cyl((x + sp, y, 2.7), 0.05, 0.32, r2=0.0, seg=6)
    hero.finish("Standin_Kaelen_183_Run", M["proxy_hero"], Cp, smooth=True)
    other.finish("Standin_Servants", M["proxy"], Cp, smooth=True)
    cloak.finish("Standin_Guards_Cloak", M["guard_cloak"], Cp, smooth=True)
    steel.finish("Standin_Guards_Steel", M["guard_steel"], Cp, smooth=True)


def build_world(sc, mood):
    P = MOODS[mood]
    w = bpy.data.worlds.new(f"Corridors_{mood}")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*P["world"], 1)
    bg.inputs["Strength"].default_value = P["world_e"]


def build_lights(Cl, mood, torch_pts):
    P = MOODS[mood]
    d = sun_dir(P["sun_el"])
    L = {}
    sd = bpy.data.lights.new("Sun_Through_Arches", "SUN")
    sd.energy = P["sun_e"]
    sd.color = P["sun_col"]
    sd.angle = math.radians(0.8)
    s = bpy.data.objects.new("Sun_Through_Arches", sd)
    Cl.objects.link(s)
    s.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    L["sun"] = s
    # cool skylight fill from the windows (no shadows) + warm bounce off the lit floor stripes
    fd = bpy.data.lights.new("Fill_Sky", "AREA")
    fd.energy = 900 * P["fill"]
    fd.color = (0.62, 0.7, 0.9)
    fd.shape = "RECTANGLE"
    fd.size, fd.size_y = 0.5, Y1 - Y0
    fd.use_shadow = False
    f = bpy.data.objects.new("Fill_Sky", fd)
    Cl.objects.link(f)
    f.location = (-X_IN + 0.3, (Y0 + Y1) / 2, 4.0)
    f.rotation_euler = (0, math.radians(90), 0)       # -Z -> +x
    L["fill"] = f
    bd = bpy.data.lights.new("Bounce_Floor", "AREA")
    bd.energy = 700 * P["fill"]
    bd.color = (1.0, 0.82, 0.62) if mood == "day" else (0.6, 0.68, 0.95)
    bd.shape = "RECTANGLE"
    bd.size, bd.size_y = 3.5, Y1 - Y0
    bd.use_shadow = False
    b = bpy.data.objects.new("Bounce_Floor", bd)
    Cl.objects.link(b)
    b.location = (0.6, (Y0 + Y1) / 2, 0.3)
    b.rotation_euler = (math.radians(180), 0, 0)
    L["bounce"] = b
    for (x, y, z, k) in torch_pts:
        # a point light 0.6 m off the wall burnt a hard white hotspot into the gold niche frame beside every
        # torch: a wide, fully feathered spot aimed across and down the corridor lights the floor, the runner
        # and anyone passing; the wall around the bracket only gets the cone's soft edge + a faint glow
        L[f"torch_{k}"] = et.flicker_light(f"Torch_Light_{k}", Cl, (x - 0.1, y, z), 150, color=(1.0, 0.5, 0.2),
                                           radius=0.25, seed=k, amount=0.25)
        tr.fire_spot(L[f"torch_{k}"], (-X_IN, y, 0.0), size_deg=150, blend=1.0, spec=0.25)
        gl = fx_fire.fire_light(f"Torch_Wall_Glow_{k}", Cl, (x - 0.35, y, z + 0.1), 6.0, color=(1.0, 0.5, 0.2),
                                radius=0.6, seed=k + 40, amount=0.2, shadow=False, jitter=0.0)
        gl.data.specular_factor = 0.0
        L[f"torch_glow_{k}"] = gl
    # soft warm key on the north doors (night: the glow of the apartments) so the run has a goal
    gd = bpy.data.lights.new("Doors_Key", "AREA")
    # (by day the doors sat in a dead-flat dusk at the end of a sunlit corridor: a stronger warm key, as if
    # bounced from the sun stripes on the pale floor, gives the bronze its relief and the gilt a glint)
    gd.energy = 130 if mood == "day" else 70
    gd.specular_factor = 0.15          # (its big soft sheen on the bronze washed the leaves out to cream)
    gd.color = (1.0, 0.72, 0.45) if mood == "day" else (1.0, 0.55, 0.25)
    gd.shape = "RECTANGLE"
    gd.size, gd.size_y = 6.0, 4.0
    gd.use_shadow = False
    g = bpy.data.objects.new("Doors_Key", gd)
    Cl.objects.link(g)
    g.location = (0.0, Y1 - 9.0, 4.0)
    g.rotation_euler = (Vector((0, Y1, 2.4)) - g.location).to_track_quat("-Z", "Y").to_euler()
    L["doors"] = g
    # service passage: the lantern is the only motivated light; a whisper of cold ambient (no shadows)
    # keeps the damp stone from going pure black on the shadow side
    ad = bpy.data.lights.new("Svc_Ambient", "AREA")
    ad.energy = 95.0
    ad.color = (0.5, 0.6, 0.8)
    ad.shape = "RECTANGLE"
    ad.size, ad.size_y = 0.3, SV_Y1 - SV_Y0
    ad.use_shadow = False
    a = bpy.data.objects.new("Svc_Ambient", ad)
    Cl.objects.link(a)
    a.location = ((SV_X0 + SV_X1) / 2, (SV_Y0 + SV_Y1) / 2, SV_H - 0.22)      # just under the lintels
    L["svc_ambient"] = a
    return L


# landscape 16:9 cameras: (lens, location, look-at)
SX = (SV_X0 + SV_X1) / 2
CAM_SPECS = {
    # establishing: symmetrical, from the south arch down the corridor to the doors
    "CAM_Pub_Wide_24": (24, (0.35, Y0 + 0.8, 1.7), (0.0, Y1, 3.2)),
    # low, close to the floor on the runner's edge, looking up the corridor (running feet, the vault)
    "CAM_Pub_Low_18": (18, (1.2, Y0 + 5.0, 0.22), (-0.4, Y0 + 15.0, 2.8)),
    # three-quarter across the corridor towards the windows: arches receding, figures against the light
    "CAM_Pub_Side_35": (35, (2.0, 14.2, 1.5), (-2.6, 24.5, 2.9)),
    # long lens from mid corridor to the doors: the guards, compression, the runner's lines
    "CAM_Pub_Doors_85": (85, (0.55, 13.5, 1.65), (0.0, Y1, 2.1)),
    # inside the service passage, low behind Adrian (a dark silhouette): his lantern throws warm light ahead
    # along the props and rubble walls, the leak around the hidden door on the left
    "CAM_Svc_Wide_21": (21, (SX + 0.04, 13.2, 1.4), (SX + 0.02, 21.0, 1.12)),
    # from beside the hidden door back at him, low: the lantern is the hot focal point (right of centre),
    # his face lit from below, the props and dripping walls closing in behind
    "CAM_Svc_Lantern_35": (35, (SX + 0.02, 18.4, 1.0), (SX + 0.2, 16.0, 1.05)),
}


def build_cameras(Cc):
    return {n: et.camera(n, Cc, lens, loc, look) for n, (lens, loc, look) in CAM_SPECS.items()}


def set_open(hinges, doors=0.0, hidden=0.0, end=0.0):
    for t in ("door_L", "door_R"):
        hinges[t].rotation_euler.z = math.radians(hinges[t]["open_deg"] * doors)
    hinges["hidden"].rotation_euler.z = math.radians(hinges["hidden"]["open_deg"] * hidden)
    hinges["end"].rotation_euler.z = math.radians(hinges["end"]["open_deg"] * end)


def align_to_study(res, study_res):
    """Move CORRIDORS_Root so SVC_PORTAL coincides with study's STUDY_PASSAGE_PORTAL (same convention:
    origin on the passage floor centre line, local +Y into the passage)."""
    bpy.context.view_layer.update()
    target = study_res["portal"].matrix_world.copy()
    local = Matrix.Translation(SVC_PORTAL)
    res["root"].matrix_world = target @ local.inverted()
    # the two "void" cards that close each passage when built alone would block the join
    for name in ("Svc_Toward_Study_Dark", "Passage_Dark_End"):
        o = bpy.data.objects.get(name)
        if o:
            o.hide_render = o.hide_viewport = True
    bpy.context.view_layer.update()
    return res["root"]


def build(sc=None, mood="day", proxies=True, atmos=True, smoke=False, lantern_loc=None):
    """Build the corridors into scene `sc`. Returns dict(cams, marks, hinges, lantern, lights, root)."""
    assert mood in MOODS, mood
    sc = sc or bpy.context.scene
    root_c = et.collection("CORR", sc.collection)
    C = et.collection("CORR_Public", root_c)
    Cs = et.collection("CORR_Service", root_c)
    Ca = et.collection("CORR_Atmos", root_c)
    Cl = et.collection("CORR_Lights", root_c)
    Cc = et.collection("CORR_Cams", root_c)
    Cm = et.collection("CORR_Marks", root_c)
    Cp = et.collection("CORR_Proxies", root_c)
    before = set(bpy.data.objects)
    M = _mats(mood)
    build_world(sc, mood)
    wins, _run = build_public(C, Ca, M)
    torch_pts = build_torches(C, Ca, M, MOODS[mood]["torches"])
    hinges = build_doors(C, M)
    hinges["hidden"] = build_hidden_door(Cs, Ca, M, mood)
    hinges["end"] = build_service(Cs, Ca, M)
    sx = (SV_X0 + SV_X1) / 2
    # default: held out to the side and ahead (0.75 m in front of Adrian's stand-in); 0.3 m in front of his chest
    # the inverse-square hotspot printed a hard lit oval on him through the toon ramp
    lantern = build_lantern(Cs, Ca, Cl, M, lantern_loc or (sx + 0.32, 16.3, 1.0))
    if atmos:
        build_shafts(Ca, M, wins, sun_dir(MOODS[mood]["sun_el"]), 1.0 if mood == "day" else 0.6)
    if smoke:
        build_smoke(Ca)
    marks = build_marks(Cm)
    if proxies:
        build_proxies(Cp, M, marks, mood)
    lights = build_lights(Cl, mood, torch_pts)
    cams = build_cameras(Cc)
    # everything new without a parent hangs under the root (for align_to_study)
    root = bpy.data.objects.new("CORRIDORS_Root", None)
    root.empty_display_type = "CUBE"
    root.empty_display_size = 0.5
    root_c.objects.link(root)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not root:
            o.parent = root
    ls = et.ink_exclude_setup(sc, Ca)
    tr._dark_ink(ls)
    tr.setup_eevee(sc)
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.fps = 24
    sc.camera = cams["CAM_Pub_Wide_24"]
    return {"cams": cams, "marks": marks, "hinges": hinges, "lantern": lantern, "lights": lights, "root": root}


if __name__ == "__main__":
    build(bpy.context.scene)
