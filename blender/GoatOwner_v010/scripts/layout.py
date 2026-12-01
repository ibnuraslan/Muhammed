# GoatOwner v010: shared layout (exec'd by 01_build.py and 02_animate.py). Metres, z up, ground z = 0.
# The yard is around the origin; the camera mostly looks north (+Y). The porch is east (+X), the shed west,
# the front fence with the sanctuary gate is south (y = FENCE_Y), the green pasture lies beyond it (y < FENCE_Y).
END = 1793
DECK = dict(x0=4.70, x1=7.40, y0=3.40, y1=9.00, top=0.60)          # porch deck (the south edge y0 is open: the fall)
TREADS = [dict(x0=4.10, x1=4.40, y0=5.55, y1=6.85, top=0.20),      # two steps up to the deck on its west side
          dict(x0=4.40, x1=4.70, y0=5.55, y1=6.85, top=0.40)]
FENCE_Y = -4.0
GATE_X = (1.6, 3.6)                                                # the open gateway in the front fence
HOUSE_X0 = 7.40                                                    # the house wall behind the porch

def ground_z(x, y):
    """walkable height: the porch deck, the two treads, else the yard (flat)."""
    if DECK["x0"] <= x <= DECK["x1"] and DECK["y0"] <= y <= DECK["y1"]:
        return DECK["top"]
    for t in reversed(TREADS):
        if t["x0"] <= x <= t["x1"] and t["y0"] <= y <= t["y1"]:
            return t["top"]
    return 0.0

# VO beats (frame = 1 + round(t * 60)), from the client's VO word timestamps (GoatOwner_v009_VO.mp3)
BEATS = [
    (1,    "The owner beat his goat with sticks"),
    (137,  "trying to make it aggressive so it would guard his property"),
    (331,  "This went on for a long time"),
    (473,  "But one day, the goat had had enough"),
    (623,  "It charged and rammed its sharp horns straight into him"),
    (846,  "Twice."),
    (908,  "He stumbled away, but the goat chased him onto the porch"),
    (1086, "and knocked him off"),
    (1159, "He hit the ground hard and died within minutes"),
    (1344, "When his body was found, the goat was captured"),
    (1521, "But instead of being put down, it was rescued and given a new home"),
]
