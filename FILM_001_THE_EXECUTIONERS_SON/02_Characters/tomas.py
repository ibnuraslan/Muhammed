import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from mpfb_tools import build_human

def build():
    body, rig = build_human("Tomas", {"gender": 1.0, "age": 0.43, "muscle": 0.4, "weight": 0.3, "height": 0.5, "proportions": 1.0,
                                      "race": {"caucasian": 0.7, "asian": 0.1, "african": 0.2}})
    print("ALLVG", [g.name for g in body.vertex_groups])
    print("SCALE", tuple(body.scale), body.parent.name if body.parent else None, tuple(rig.scale), tuple(rig.matrix_world.translation))
    return body, rig
