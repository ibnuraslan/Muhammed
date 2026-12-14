"""ALDRIC - protagonist, the royal executioner (original character, Film 001 bible).
46 years old, ~190 cm, broad shoulders, heavy build, greying black beard, damaged left eyebrow,
heavy leather clothing, exhausted eyes. Slow, deliberate movement.

Style: stylised and painted, not realistic. The MPFB human is only the skeleton and base proportions;
shapes are exaggerated (angular jaw, heavy brow, sharp cheekbones), skin is painted (no texture),
hair and beard are sculpted graphic shapes."""
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from mpfb_tools import build_human, equip
from stylize import restyle_materials, group_bbox, attach, extract_region
from shapes import hair_shell, ribbon, beard_mass, ink_line
from look import toon, flat

MACRO = {
    "gender": 1.0, "age": 0.68, "muscle": 0.9, "weight": 0.66, "height": 0.66, "proportions": 1.0,
    "race": {"caucasian": 0.6, "asian": 0.15, "african": 0.25},
}
FACE = {   # exaggerated for a graphic, angular face
    "head/head-rectangular": 0.8,
    "head/head-scale-vert-decr": 0.2,
    "chin/chin-width-incr": 0.8,
    "chin/chin-prominent-incr": 0.6,
    "chin/chin-height-incr": 0.3,
    "cheek/l-cheek-bones-incr": 0.9, "cheek/r-cheek-bones-incr": 0.9,
    "cheek/l-cheek-volume-decr": 0.6, "cheek/r-cheek-volume-decr": 0.6,
    "eyebrows/eyebrows-trans-down": 0.6,
    "eyebrows/eyebrows-trans-forward": 0.6,
    "eyebrows/eyebrows-angle-down": 0.4,
    "forehead/forehead-nubian-incr": 0.4,
    "nose/nose-width2-incr": 0.5,
    "nose/nose-hump-incr": 0.6,
    "mouth/mouth-angles-down": 0.5,
    "mouth/mouth-scale-horiz-incr": 0.2,
    "neck/neck-scale-horiz-incr": 0.8,
    "eyes/l-eye-height2-decr": 0.4, "eyes/r-eye-height2-decr": 0.4,
}
PALETTE = {
    "skin": (0.56, 0.36, 0.26), "skin_shadow": (0.18, 0.08, 0.08), "rim": (1.0, 0.62, 0.38),
    "brow": (0.07, 0.06, 0.06), "hair": (0.09, 0.08, 0.08), "hair_hi": (0.45, 0.43, 0.42),
}


def build():
    body, rig = build_human("Aldric", MACRO, FACE)
    parts = equip(body, skin=None, eyes="brown", eyebrows="eyebrow010", eyelashes="eyelashes02", hair=None)
    restyle_materials(body, parts, PALETTE)
    lo, hi = group_bbox(body, "head")
    c = (lo + hi) / 2
    sx, sy, sz = (hi - lo) / 2
    hairm = toon("Aldric_hair", PALETTE["hair"], (0.02, 0.02, 0.02), hi=PALETTE["hair_hi"], rim_amt=0.25, paint=0.12)
    grey = toon("Aldric_grey", (0.36, 0.35, 0.34), (0.08, 0.08, 0.09), hi=(0.6, 0.58, 0.56), paint=0.12)
    head_parts = []
    eyes_z = lo.z + (hi.z - lo.z) * 0.58          # approx eye line
    mouth_z = lo.z + (hi.z - lo.z) * 0.30         # approx mouth line
    front_y = lo.y
    # cropped hair: the scalp above the hairline, swept back (hairline lower at the temples)
    def scalp(co, g):
        if g.get("head", 0) < 0.5:
            return False
        rel_y = (co.y - lo.y) / (hi.y - lo.y)          # 0 front .. 1 back
        hairline = eyes_z + (hi.z - lo.z) * (0.26 - 0.1 * abs(co.x - c.x) / sx)
        return co.z > hairline - rel_y * (hi.z - lo.z) * 0.5
    head_parts.append(extract_region(body, "Aldric_hair", scalp, hairm, thickness=0.012, offset=0.003))
    # beard: jaw, chin and lower cheeks below the mouth corners, plus a moustache band
    def beard(co, g):
        if g.get("head", 0) < 0.3 and g.get("neck03", 0) < 0.3:
            return False
        rel_y = (co.y - lo.y) / (hi.y - lo.y)
        if rel_y > 0.62:                                   # not behind the jaw angle
            return False
        lip_gap = abs(co.x - c.x) < sx * 0.22 and mouth_z - (hi.z - lo.z) * 0.05 < co.z < mouth_z + (hi.z - lo.z) * 0.03
        if lip_gap:
            return False
        cheek_line = mouth_z + (hi.z - lo.z) * (0.08 + 0.12 * min(1, abs(co.x - c.x) / sx))
        return co.z < cheek_line and co.z > lo.z - (hi.z - lo.z) * 0.12
    bd = extract_region(body, "Aldric_beard", beard, hairm, thickness=0.018, offset=0.004)
    head_parts.append(bd)
    # grey streaks at the chin: a second, slightly smaller layer
    def chin(co, g):
        return beard(co, g) and abs(co.x - c.x) < sx * 0.35 and co.z < mouth_z - (hi.z - lo.z) * 0.08
    head_parts.append(extract_region(body, "Aldric_beardgrey", chin, grey, thickness=0.01, offset=0.012))
    # thin scar through the LEFT eyebrow (character's left = +x)
    scar = flat("Aldric_scar", (0.42, 0.18, 0.16))
    head_parts.append(ink_line("Aldric_browscar", None, [(c.x + sx * 0.36, lo.y + 0.012, eyes_z + (hi.z - lo.z) * 0.12),
                                                         (c.x + sx * 0.42, lo.y + 0.008, eyes_z + (hi.z - lo.z) * 0.06),
                                                         (c.x + sx * 0.47, lo.y + 0.012, eyes_z - (hi.z - lo.z) * 0.0)], scar, 0.0012))
    print("HEADBOX", [round(v, 3) for v in lo], [round(v, 3) for v in hi], "body scale", tuple(body.scale), "rig", rig.name)
    for o in head_parts:
        attach(o, rig, "head")
    bpy.context.view_layer.update()
    for o in head_parts[:2]:
        print("PLACED", o.name, [round(v, 3) for v in o.matrix_world.translation])
    return body, rig
