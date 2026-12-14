"""ALDRIC - protagonist, the royal executioner (original character, Film 001 bible).
46 years old, 190 cm, broad shoulders, heavy build, greying black beard, damaged left eyebrow,
heavy leather clothing, exhausted eyes. Slow, deliberate movement."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from mpfb_tools import build_human, equip

MACRO = {
    "gender": 1.0,
    "age": 0.66,          # ~46 years (MPFB: 0.5 = 25, 1.0 = 90)
    "muscle": 0.78,
    "weight": 0.62,
    "height": 0.6,        # ~190 cm
    "proportions": 0.75,
    "race": {"caucasian": 0.6, "asian": 0.15, "african": 0.25},
}
FACE = {
    "head/head-square": 0.55,
    "chin/chin-width-incr": 0.45,
    "chin/chin-prominent-incr": 0.35,
    "eyebrows/eyebrows-trans-down": 0.35,
    "eyebrows/eyebrows-angle-down": 0.25,
    "cheek/l-cheek-bones-incr": 0.4,
    "cheek/r-cheek-bones-incr": 0.4,
    "nose/nose-width2-incr": 0.3,
    "mouth/mouth-angles-down": 0.3,
    "neck/neck-scale-horiz-incr": 0.5,
}


def build():
    body, rig = build_human("Aldric", MACRO, FACE)
    parts = equip(body, skin="middleage_caucasian_male", eyes="brown", eyebrows="eyebrow010",
                  eyelashes="eyelashes02", hair="short02")
    return body, rig
