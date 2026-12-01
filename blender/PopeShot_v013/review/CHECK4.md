# v013 client fix 1 (relayed by the director): the Pope's arm and hand at the rail
Client note: "In the vehicle scene the Pope's arm and hand at the rail look weird: a puffy white sleeve blob, and the hand is malformed."

## Causes and fixes (nothing else changed)
1. **Sleeve blob:** the cassock bodice (a garment built around his torso) had copied upper-arm weights, so its shoulder ballooned around the arm. It is now weighted to the torso bones only (spine, neck, pelvis), and vertices with no torso weight nearby search further for one. The real shirt sleeve now follows the arm.
2. **Malformed hand:** the right hand was a closed fist sitting on top of the bar, not round it. It now rests palm-down on the rail with the fingers relaxed and draped over the front of the bar (`cup_hold`). Measured clearance from hand to bar: 1-3 mm while he stands, 8 mm while he is bent over, never inside.

## Checks
- Close renders of both arms every 10th frame through the whole vehicle scene (f1-232 and f441-556): `fix1_right_arm_closeups.jpg`, `fix1_left_arm_closeups.jpg`. The sleeve follows the arm, the hand rests on the rail, and the waving hand shows clearly defined fingers.
- One full preview (`preview.mp4`, every 5th frame), watched start to finish. The other scenes are unchanged and show no regressions.
- clip_scan: 0 bad ranges. limb_check: the same documented near-shoulder points as before.
- Render check on the new package: PASS. f20 80 s, f740 84 s, f1440 72 s.
