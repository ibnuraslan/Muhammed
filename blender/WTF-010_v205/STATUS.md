# WTF-010_v205 build status (earlier logs: ../WTF-010_v201..v204/STATUS.md)

## Dec 29: director final review of v204 = FAIL on 3 points; everything else passes
1. 4.0-5.25 s: an empty tank with a headless torso -> MAIN's face + the robot in the tank, with hard reframes to and from the motor.
2. 5.5-6.25 s: a yellow-green rectangle. Diagnosed by hiding objects one at a time: the tank's side glass (its fresnel gloss reflected
   his shirt). Fixed to clear glass; the water body is top-face only.
3. White teeth block at 1.25 s and 5.5 s -> darker, rough teeth; mouth-open shapes at 35%.
- Re-render of 484 preview frames started (3 workers, detached).
