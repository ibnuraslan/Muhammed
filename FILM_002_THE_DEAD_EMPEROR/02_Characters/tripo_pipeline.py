"""THE DEAD EMPEROR - Tripo characters -> restyled, rigged, painted .blend files.

Usage (from the film folder):
  python3 02_Characters/tripo_pipeline.py tomas [aldric ...]     # writes 02_Characters/rigged/<name>.blend
  python3 02_Characters/tripo_pipeline.py all

Everything generic lives in lib/tripo_rig.py; this file is only the per-character config.
Config keys (all optional except glb/height):
  height        final height in metres
  import_height scale the overrides were measured at (default: height); reproportion then scales to height
  torso_scale   stretch factor between hip and lower chest
  arm_scale     stretch factor of the arm (shoulder -> wrist; the hand rides rigidly)
  hands         MPFB macro dict -> replace the Tripo hands with clean MPFB hands (tripo_rig.replace_hands)
  beard         True/dict: facial hair rides the head/jaw (beard follows the jaw, moustache the upper lip)
  over          landmark overrides (see tripo_rig.landmarks): *_zf = fraction of height, joints = (x, y, z)
                for the character's LEFT side (+X), mirrored automatically
  face_over     face landmark overrides (eye.L as (x, z), eye_w/eye_h half sizes, mouth_z, mouth_w ...)
  head_scale    head size factor about the neck pivot (proportions: aim 7-8 heads)
  leg_scale     stretch factor between ankle top and hip
  sculpt        list of face edits (tripo_rig.sculpt)
  eyes          stylised eye design (half width/height in eye_w units, tilt, iris colour ...)
  scars         painted into a copy of the base texture (polylines in face-landmark space)
  face_rig      False for a helmeted face (only head/jaw)
  mh_face       dict: replace the face skin with a conformed MakeHuman head (real eyes, lids, mouth; lib/mh_face.py):
                macro (MPFB gender/age/...), targets (MPFB modelling targets), iris_col, skin/lip/brow colours,
                unit_gain, lid_rest ... (see mh_face.install)
  robe          True: long garment between the legs -> leg weights blended across the hem
"""
import os
import sys

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(FILM, "lib"))
TRIPO = os.path.join(FILM, "02_Characters", "tripo")
OUT = os.path.join(FILM, "02_Characters", "rigged")

CHARACTERS = {
    "tomas": dict(
        height=1.80,
        hands=dict(gender=1.0, muscle=0.65, weight=0.45, age=0.3),
        over=dict(chin_zf=1.365 / 1.80),
        head_scale=0.62, leg_scale=1.24, pivot_f=0.2,
        sculpt=[
            dict(at="nose", off=(0, 0.07, 0.01), r=(0.11, 0.11, 0.09), scale=(0.66, 0.75, 0.9)),   # less bulbous
            dict(at="eye", sym=True, off=(0, 0.05, 0), r=(0.10, 0.07, 0.07), scale=(1.0, 0.7, 0.9)),
            dict(at="eye", sym=True, r=(0.12, 0.1, 0.09), smooth=6, amt=0.6),          # soften the old eye rim
            dict(at="brow", sym=True, r=(0.11, 0.08, 0.045), move=(0, -0.014, -0.004)),           # brow ridge
            dict(at="eye", sym=True, off=(0.06, 0.02, -0.08), r=(0.07, 0.07, 0.06), move=(0.006, -0.005, 0.004)),
            dict(at="mouth", sym=True, off=(0.11, 0.02, 0.05), r=(0.06, 0.06, 0.06), move=(-0.009, 0.006, 0)),
            dict(at="chin", off=(0, -0.02, 0.05), r=(0.12, 0.09, 0.08), scale=(1.12, 1.0, 1.0)),
        ],
        eyes=dict(erase_r=(1.9, 2.2), iris_col=(0.10, 0.055, 0.03), w=0.95, lash=0.24),
        tints=[dict(at="nose", r=(0.07, 0.1, 0.06), sat=0.75, val=0.97)],
        stubble=dict(amount=0.12),
    ),
    "aldric": dict(
        height=2.13,            # production_breakdown.md: 213 cm (no shot/env scene references him yet - nothing to re-block)
        import_height=1.85,     # the landmark overrides below were measured at this import scale
        over={"neck_zf": 1.52 / 1.85, "chin_zf": 1.575 / 1.85, "hip_zf": 0.80 / 1.85, "hip_x": 0.12,
              "shoulder.L": (0.30, 0.0, 1.40), "elbow.L": (0.50, 0.03, 1.08), "wrist.L": (0.58, -0.02, 0.88),
              "handtip.L": (0.62, -0.06, 0.72)},
        face_over={"eye.L": (0.034, 1.677), "eye_w.L": 0.016, "eye_h.L": 0.008, "mouth_w": 0.028},
        head_scale=0.78, leg_scale=1.55, torso_scale=1.08, arm_scale=1.2,
        sculpt=[
            dict(at="nose", off=(0, 0.06, 0.0), r=(0.09, 0.09, 0.08), scale=(0.86, 0.9, 0.95)),
        ],
        hands=dict(gender=1.0, muscle=1.0, weight=0.7, age=0.7, size=1.4, girth=1.35),
        cloth=dict(preset="coat"),
        eyes=dict(erase_r=(1.6, 1.8), w=1.0, h_top=0.6, h_bot=0.45, iris=0.95, iris_col=(0.30, 0.34, 0.37),
                  lash=0.22, tilt=3.0),
        # "an old pale scar across his left cheek and another through his right eyebrow" (breakdown)
        scars=[dict(pts=[("eye.L", (-0.012, -0.065)), ("eye.L", (0.03, -0.15)), ("eye.L", (0.075, -0.26))], width=0.028,
                    color=(0.90, 0.72, 0.66), edge_color=(0.36, 0.16, 0.14)),
               dict(pts=[("brow.R", (0.012, 0.075)), ("brow.R", (0.0, 0.0)), ("brow.R", (-0.01, -0.04))], width=0.02,
                    color=(0.88, 0.70, 0.64), edge_color=(0.42, 0.22, 0.20))],
        mouth_line=False, robe=True, teeth=False, mouth_depth=0.08, beard=True,
    ),
    "kaelen": dict(
        height=1.83,
        hands=dict(gender=1.0, muscle=0.55, weight=0.45, age=0.35),
        cloth=dict(preset="robe"),
        over={"neck_zf": 1.47 / 1.83, "chin_zf": 1.515 / 1.83, "hip_zf": 0.88 / 1.83, "hip_x": 0.10,
              "shoulder.L": (0.19, 0.0, 1.43), "elbow.L": (0.47, -0.02, 1.42), "wrist.L": (0.76, -0.05, 1.41),
              "handtip.L": (0.88, -0.06, 1.41)},
        face_over={"mouth_z": 1.557, "mouth_w": 0.025},
        head_scale=0.95, leg_scale=1.0, robe=True,
        sculpt=[dict(at="nose", off=(0, 0.06, 0.0), r=(0.09, 0.09, 0.08), scale=(0.85, 0.9, 0.95))],
        eyes=dict(w=0.9, h_top=0.55, h_bot=0.38, iris_col=(0.07, 0.05, 0.04), lash=0.26, tilt=8.0),
    ),
    "adrian": dict(
        height=1.78,
        hands=dict(gender=1.0, muscle=0.4, weight=0.35, age=0.5, size=1.2, color="sample"),   # thin black gloves
        cloth=dict(preset="coat"),
        over={"hip_zf": 0.88 / 1.78, "hand_len": 0.085, "chin_zf": 1.505 / 1.78},
        face_over={"eye.L": (0.038, 1.63), "eye_w.L": 0.016, "eye_h.L": 0.007, "mouth_z": 1.549, "mouth_w": 0.022},
        head_scale=0.96, leg_scale=1.0,
        sculpt=[dict(at="nose", off=(0, 0.06, 0.0), r=(0.09, 0.09, 0.08), scale=(0.85, 0.9, 0.95))],
        eyes=dict(w=0.85, h_top=0.5, h_bot=0.36, iris=1.3, iris_col=(0.09, 0.06, 0.045), lash=0.24, tilt=5.0),
        # MakeHuman animation head (lib/mh_face.py) instead of the painted Tripo face
        mh_face=dict(macro=dict(gender=1.0, age=0.62, muscle=0.5, weight=0.35),
                     targets={"mouth/mouth-upperlip-volume-decr": 1.0, "mouth/mouth-lowerlip-volume-decr": 0.9,
                              "eyebrows/eyebrows-trans-down": 0.15, "cheek/l-cheek-bones-incr": 0.4,
                              "cheek/r-cheek-bones-incr": 0.4, "eyes/l-eye-corner2-up": 0.25,
                              "eyes/r-eye-corner2-up": 0.25, "eyes/l-eye-scale-incr": 0.6,
                              "eyes/r-eye-scale-incr": 0.6},
                     cheek_fit=1.0, beard_shadow=0.45,
                     iris_col=(0.13, 0.075, 0.045), lip_tint=(0.93, 0.80, 0.78)),
    ),
    # Erwin is also the base for Garran (prison re-dress): keep this entry plain; Garran = dict(CHARACTERS["erwin"], ...)
    "erwin": dict(
        height=1.88,
        hands=dict(gender=1.0, muscle=0.4, weight=0.4, age=0.9),
        cloth=dict(preset="robe"),
        over={"neck_zf": 1.53 / 1.88, "chin_zf": 1.62 / 1.88, "hip_zf": 0.93 / 1.88, "hip_x": 0.10,
              "shoulder.L": (0.20, 0.0, 1.44), "elbow.L": (0.42, -0.02, 1.43), "wrist.L": (0.63, -0.05, 1.42),
              "handtip.L": (0.78, -0.07, 1.42)},
        face_over={"eye.L": (0.041, 1.736), "eye_w.L": 0.015, "eye_h.L": 0.0075, "mouth_w": 0.026,
                   "brow.L": (0.045, 1.752)}, teeth=False, mouth_depth=0.06, beard=True,
        head_scale=0.93, leg_scale=1.0, robe=True,
        sculpt=[dict(at="nose", off=(0, 0.06, 0.0), r=(0.09, 0.09, 0.08), scale=(0.88, 0.92, 0.96))],
        eyes=dict(w=0.9, h_top=0.5, h_bot=0.38, iris_col=(0.30, 0.32, 0.34), lash=0.2, tilt=0.0, crease_amt=0.6,
                  erase_r=(2.3, 2.6), brow_keep=0.25),
        mouth_line=False,
    ),
    "seraphine": dict(
        height=1.70,
        hands=dict(gender=0.0, muscle=0.4, weight=0.35, age=0.4, size=1.0),
        cloth=dict(preset="robe"),
        over={"neck_zf": 1.41 / 1.70, "chin_zf": 1.44 / 1.70, "hip_zf": 0.83 / 1.70, "hip_x": 0.085,
              "shoulder.L": (0.15, 0.0, 1.25), "elbow.L": (0.33, -0.03, 1.22), "wrist.L": (0.52, -0.05, 1.20),
              "handtip.L": (0.68, -0.08, 1.17)},
        face_over={"eye.L": (0.034, 1.551), "eye_w.L": 0.016, "eye_h.L": 0.009, "mouth_z": 1.480, "mouth_w": 0.02},
        head_scale=0.94, leg_scale=1.0, robe=True,
        # "sharp, intelligent face, high cheekbones" (breakdown): harder cheekbone planes, hollow below them,
        # narrower jaw, defined chin, straighter lower brow - less doll-like
        sculpt=[dict(at="nose", off=(0, 0.06, 0.0), r=(0.09, 0.09, 0.08), scale=(0.88, 0.9, 0.95)),
                dict(at="eye", sym=True, off=(0.10, 0.0, -0.10), r=(0.08, 0.09, 0.06), move=(0.008, -0.012, 0.007)),
                dict(at="mouth", sym=True, off=(0.17, 0.05, 0.08), r=(0.07, 0.08, 0.07), move=(-0.012, 0.012, 0.0)),
                dict(at="chin", off=(0, 0.10, 0.10), r=(0.32, 0.26, 0.15), scale=(0.90, 1.0, 1.0)),
                dict(at="chin", off=(0, 0.0, 0.03), r=(0.08, 0.08, 0.06), move=(0, -0.008, -0.005)),
                dict(at="brow", sym=True, r=(0.11, 0.08, 0.045), move=(0, -0.008, -0.004)),
                dict(at="eye", sym=True, r=(0.12, 0.1, 0.09), smooth=6, amt=0.5)],
        eyes=dict(w=0.82, h_top=0.5, h_bot=0.36, iris_col=(0.08, 0.05, 0.04), lash=0.26, tilt=6.0, erase_r=(2.4, 2.8),
                  brow_keep=0.25),
        mouth_line_col=(0.45, 0.17, 0.17),
        mh_face=dict(macro=dict(gender=0.0, age=0.45, muscle=0.5, weight=0.35),
                     targets={"cheek/l-cheek-bones-incr": 0.6, "cheek/r-cheek-bones-incr": 0.6,
                              "eyes/l-eye-corner2-up": 0.25, "eyes/r-eye-corner2-up": 0.25,
                              "eyes/l-eye-scale-incr": 0.8, "eyes/r-eye-scale-incr": 0.8},
                     cheek_fit=1.0, lid_rest=0.1, slit_rest=0.25, blush_amt=0.45,
                     iris_col=(0.12, 0.07, 0.045), brow_thick=0.6, lip_tint=(0.89, 0.70, 0.68),
                     tuck_ears=True),          # ears are under the hair
    ),
    "guard": dict(
        height=1.82,
        over={"neck_zf": 1.50 / 1.82, "chin_zf": 1.555 / 1.82, "hip_zf": 0.88 / 1.82, "hip_x": 0.10,
              "shoulder.L": (0.22, 0.0, 1.36), "elbow.L": (0.42, -0.01, 1.31), "wrist.L": (0.62, -0.03, 1.26),
              "handtip.L": (0.80, -0.04, 1.21)},
        face_over={"eye.L": (0.03, 1.66), "eye_w.L": 0.014, "eye_h.L": 0.008, "mouth_z": 1.585, "mouth_w": 0.02},
        head_scale=0.95, leg_scale=1.0, robe=True,
        face_rig=False, eyes=None, mouth_line=False,          # helmet: jaw control only
        hands=dict(gender=1.0, muscle=0.6, weight=0.5, size=1.1, color="sample"),    # steel gauntlets
        cloth=dict(preset="coat"), armour=dict(sat=0.22),
    ),
}


def build(name, stages=None, save=True):
    import tripo_rig as T
    cfg = CHARACTERS[name]
    return T.build_character(name, os.path.join(TRIPO, name + ".glb"), cfg, OUT if save else None, stages=stages)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    names = list(CHARACTERS) if args == ["all"] else args
    for n in names:
        build(n)
