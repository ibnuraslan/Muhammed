# exec'd from perf.py for ROLE 'NB': MAIN as her NEIGHBOUR. He watches her pour and shakes his head (B2 insert + B3, background
# of B5-B7), his own yard floods next door (B13-B15, his house at x = NBX), he swats the mosquitoes, and he reacts to the
# notice and the fine from the property line (B16-B17).
NBX = 20.5
stance(1, 2.6, 3.8, ZL, -147)            # B1-B7 on her lawn edge by the driveway, watching her (faces her at the drain)
stance(780, 60.0, 40.0, -30.0, 0)        # B8-B12: off camera (the section is her pipe)
stance(1520, NBX + 0.55, 1.90, ZW, -90)  # B13 at his own curb as the water rises (steps back 1590-1625)
WALK['b13'] = (1590, 1626, (NBX + 0.55, 1.90), (NBX + 0.65, 2.55))
stance(1669, NBX + 2.4, 4.6, ZL, -100)   # B14 on his flooded lawn
stance(1812, NBX + 2.1, 4.2, ZL, -95)    # B15 swatting
stance(2048, 1.9, 1.95, ZW, 178)         # B16-B17 at the property line on the sidewalk, watching her read the notice
# ---------------------------------------------------------------- B1-B7: watches, arms folded is forbidden -> hands on hips, head shakes
legs(1, 'stand'); legs(779, 'stand')
for f in (1, 779):
    hand('R', f, W(f, 0.02, -0.215, 1.00), WD(f, (0.45, 0.25, -0.85)), WD(f, (-0.2, 1, 0)), 1.0, 'out')
    hand('L', f, W(f, 0.02, 0.215, 1.00), WD(f, (0.45, -0.25, -0.85)), WD(f, (-0.2, -1, 0)), 1.0, 'out')
grip(RIGO, 1, 'R', 'cup'); grip(RIGO, 1, 'L', 'cup')
body(1, 0, 10, 0, 0); body(100, 1, 14, -4, 0)
for k, f in enumerate(range(128, 168, 7)):            # the head shake in his insert (B2, 126-169)
    body(f, 1, 14, 16 if k % 2 else -16, 0)
body(170, 1, 12, 0, 0); body(200, 1, 12, 10, 2); body(208, 1, 12, -10, -2); body(216, 1, 12, 8, 0); body(240, 1, 10, 0, 0)
body(400, 1, 10, -6, 0); body(560, 1, 12, 4, 0); body(690, 1, 10, -12, 0); body(700, 1, 10, 12, 0); body(710, 1, 10, -10, 0); body(779, 1, 10, 0, 0)
fb(1, 'neutral'); fb(60, 'frown_s', 10); fb(128, 'disgust', 6); fb(150, 'frown_s', 8); fb(200, 'annoyed_s', 8); fb(420, 'suspicious', 10); fb(690, 'disgust', 8)
# ---------------------------------------------------------------- B8-B12: off camera
rest('R', 780); rest('L', 780)
# ---------------------------------------------------------------- B13 (1520-1668): rain, water rises, steps back (legs/feet + face)
rest('R', 1520); rest('L', 1520)
hand('R', 1520, W(1520, 0.1, -0.2, 0.9), WD(1520, (0.2, 0, -1)), WD(1520, (0, 1, 0)), 0.0)
hand('L', 1520, W(1520, 0.1, 0.2, 0.9), WD(1520, (0.2, 0, -1)), WD(1520, (0, -1, 0)), 0.0)
legs(1520, 'stand'); legs(1588, 'stand'); walk_cycle(1590, 1626); legs(1630, 'stand')
body(1520, 2, 18, 0, 0); body(1560, 4, 26, 8, 0); body(1600, -4, 10, -6, 0); body(1630, -2, 16, 0, 0); body(1668, 0, 20, 6, 0)
fb(1520, 'worried', 8); fb(1570, 'eyeswide', 6); fb(1600, 'dismay', 8); fb(1640, 'worried', 8)
# ---------------------------------------------------------------- B14 (1669-1811): flooded lawn, looks around, arms a little out
legs(1669, 'stand'); legs(1811, 'stand')
body(1669, 0, 6, -30, 0); body(1700, 0, 4, 20, -3); body(1730, 0, 10, 45, 2); body(1760, 0, 2, -20, 3); body(1790, 2, 14, 0, 0); body(1811, 2, 10, -10, 0)
for f in (1669, 1700, 1740, 1780, 1811):
    hand('R', f, W(f, 0.12, -0.36, 1.0), WD(f, (0.3, -0.4, -0.8)), WD(f, (0, 0, -1)), 1.0, 'out')
    hand('L', f, W(f, 0.12, 0.36, 1.0), WD(f, (0.3, 0.4, -0.8)), WD(f, (0, 0, -1)), 1.0, 'out')
grip(RIGO, 1669, 'R', 'flat'); grip(RIGO, 1669, 'L', 'flat')
fb(1669, 'dismay', 6); fb(1700, 'dismay_peak', 6); fb(1730, 'worried', 8); fb(1760, 'dismay', 8); fb(1790, 'annoyed_s', 8)
# ---------------------------------------------------------------- B15 (1812-2047): mosquitoes; left hand waves them off (palm >= 12 cm from the face)
legs(1812, 'stand'); legs(2047, 'stand')
body(1812, 0, 8, 0, 0); body(1900, -2, -6, 10, 0); body(1940, -4, -10, -12, 3); body(1980, -4, -8, 14, -3); body(2020, -2, -4, -8, 2); body(2047, 0, 0, 0, 0)
hand('R', 1812, W(1812, 0.12, -0.36, 1.0), WD(1812, (0.3, -0.4, -0.8)), WD(1812, (0, 0, -1)), 1.0, 'out')
hand('R', 1900, W(1900, 0.10, -0.25, 0.92), WD(1900, (0.2, 0, -1)), WD(1900, (0, 1, 0)), 0.0)
hand('L', 1812, W(1812, 0.12, 0.36, 1.0), WD(1812, (0.3, 0.4, -0.8)), WD(1812, (0, 0, -1)), 1.0, 'out')
for k, f in enumerate(range(1960, 2031, 10)):
    sgn = 1 if k % 2 else -1
    hand('L', f, W(f, 0.42, 0.10 + 0.14 * sgn, 1.50), WD(f, (0.1, 0.25 * sgn, 1)), WD(f, (1, 0, 0)), 1.0, 'out')
hand('L', 1950, W(1950, 0.30, 0.25, 1.25), WD(1950, (0.1, 0.0, 1)), WD(1950, (1, 0, 0)), 1.0, 'out')
hand('L', 2040, W(2040, 0.30, 0.25, 1.22), WD(2040, (0.1, 0.0, 1)), WD(2040, (1, 0, 0)), 1.0, 'out')
hand('L', 2047, W(2047, 0.24, 0.26, 1.10), WD(2047, (0.3, 0.1, 0.6)), WD(2047, (1, 0, 0)), 1.0, 'out')
grip(RIGO, 1950, 'L', 'flat'); grip(RIGO, 2040, 'L', 'flat'); grip(RIGO, 1900, 'R', 'relaxed')
fb(1812, 'worried', 8); fb(1892, 'eyeswide', 6); fb(1930, 'disgust', 8); fb(1965, 'wince', 6); fb(2000, 'disgust', 8); fb(2030, 'wince', 8)
# ---------------------------------------------------------------- B16-B17 (2048-2455): at the property line; reacts to the notice and the fine
legs(2048, 'stand'); legs(FEND, 'stand')
for f in (2048, FEND):
    hand('R', f, W(f, 0.02, -0.215, 1.00), WD(f, (0.45, 0.25, -0.85)), WD(f, (-0.2, 1, 0)), 1.0, 'out')
    hand('L', f, W(f, 0.02, 0.215, 1.00), WD(f, (0.45, -0.25, -0.85)), WD(f, (-0.2, -1, 0)), 1.0, 'out')
grip(RIGO, 2048, 'R', 'cup'); grip(RIGO, 2048, 'L', 'cup')
body(2048, 0, 8, 0, 0); body(2147, 0, 6, 4, 0)
for k, f in enumerate(range(2150, 2200, 8)): body(f, 0, 8, 14 if k % 2 else -14, 0)
body(2205, 0, 8, 0, 0); body(2267, -2, -4, 0, 0); body(2290, 0, 4, 0, 0)
for k, f in enumerate(range(2351, 2400, 8)): body(f, 0, 10, 12 if k % 2 else -12, 0)
body(2405, 2, 14, 0, 0); body(FEND, 3, 16, 0, 0)
fb(2048, 'neutral', 8); fb(2100, 'suspicious', 8); fb(2150, 'disgust', 6); fb(2267, 'shock_peak', 6); fb(2300, 'eyeswide', 8); fb(2351, 'regret_s', 8); fb(2411, 'regret_s', 8)
