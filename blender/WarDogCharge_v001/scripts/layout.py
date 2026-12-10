# WarDogCharge v001: shared layout and beat frames, built to the client VO (C08_VO.mp3, 28.6 s; frame = 1 + round(s * 60)).
END = 1760
BEATS = [  # beat, first frame (first word of the beat in the VO), first words
    ("B1_breakfree", 1, "The dog broke free from his handler"),
    ("B2_run", 86, "and ran directly toward an enemy machine gun position"),
    ("B3_firing", 260, "that was firing at his unit."),
    ("B4_jump", 377, "When he reached it, he jumped inside"),
    ("B5_attack", 499, "and began attacking the soldiers with his teeth and claws."),
    ("B6_surrender", 692, "The soldiers panicked, and several of them surrendered."),
    ("B7_flee", 872, "One tried to run away,"),
    ("B8_chase", 949, "but the dog chased him down, grabbed him,"),
    ("B9_drag", 1079, "and dragged him back toward the others."),
    ("B10_injured", 1226, "He was injured during the fight,"),
    ("B11_guard", 1322, "but he kept attacking until the threat to his unit was gone."),
    ("B12_medals", 1519, "Afterward, he was awarded multiple medals for what he had done."),
]
WORD = {"broke": 24, "free": 35, "handler": 65, "jumped": 453, "inside": 476, "teeth": 626, "surrendered": 808,
        "run": 907, "chased": 984, "grabbed": 1037, "dragged": 1091, "others": 1173, "injured": 1246, "gone": 1472,
        "awarded": 1574, "medals": 1634, "done": 1693}
PARA_Y = 0.0                 # our sandbag parapet line (front face toward -Y)
NEST = (0.0, -62.0, 0.0)     # enemy machine-gun nest centre
NEST_R = 2.3
SLOT_HALF = 0.30             # half-angle of the firing slot (rad): ~1.36 m wide
SLOT_ROWS = (3, 6)           # rows removed for the slot: z 0.465 .. 1.085
GUN_XY = (-0.30, 1.45)       # tripod position relative to the nest centre
CRATE_POS = (-1.6, PARA_Y, 0.78)
CEREMONY = (70.0, 12.0, 0.0)
BANNER_DY = 3.2
DOG_SCALE = 0.92
MEDAL_FLIP = False
HEDGEHOGS = [(-5.5, -14, 0.4), (6.0, -26, 1.1), (-7.0, -37, 2.0), (8.5, -47, 0.2), (-6.8, -56, 0.9), (12, -8, 0.3), (-11, -22, 1.3), (16, -86, 0.6)]
WIRES = [(-3.6, -10, 0.05), (4.4, -18, -0.1), (-4.2, -30, 0.0), (5.0, -36, 0.2), (-5.5, -45, 0.1), (8, -60, 0.4), (-8, -66, 0.2)]
CRATERS = [(3.2, -7.0, 1.2), (-3.6, -21.0, 1.6), (3.1, -41.0, 1.3), (-7.5, -30.0, 2.0), (7.0, -55.0, 1.5), (-10, -6, 1.8), (-6, -76, 1.6)]
SMOKE_COLUMNS = [(-14, -34, 14), (18, -70, 18), (-26, -88, 22), (11, -12, 10), (-9, -100, 20), (30, -30, 16), (-20, -58, 12)]
RUN_END = (3.2, -73.5)       # (old) unused
STACK = (1.4, -71.6)         # the supply-crate stack the runner dives behind (centre, long axis along X)
