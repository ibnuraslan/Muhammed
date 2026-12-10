# InsuranceLegs v002: finger / contact scan (director's mandatory check) and fixes

Source v001 (md5 `f66e63022ed654dc8af2852633a0100e`) is untouched. v002 package md5 `6e2c32b48352f49abab2a52a8d0e45ec`.

## Method
- `scripts/fingerscan.py` (hands mode): every frame 1–2371. Every evaluated hand vertex of all three bodies (dominant bone group finger*, metacarpal*, wrist*) casts a ray 12 cm UP against every visible non-character mesh near the hand. Hitting the underside of an up-facing face means the vertex is below that surface top. A 2 cm ray DOWN records the contact gap.
- Body mode: the same test on every 4th vertex of each whole body, every 3rd frame, to catch legs and hips in furniture.
- `scripts/fingerscan_verify.py`: every hit is re-tested with a crossing count on 3 rays (inside or outside) and the true depth to the nearest surface, which removes the false positives of the first test (thin planes, snow flakes).
- Full-res close-up crops at each contact type, plus the 6 render-check frames.

## Found in v001 (all fixed in v002)
| What | Frames (VO) | Depth | Fix |
|---|---|---|---|
| Wrap grip (a near-closed fist with a ~4 mm hollow) round the gurney push bar, the bike grips and the stamp knob: the bar ran through the palm and fingers | gurney 1–~360, ride ~365–663, stamp ~2130–2200 | up to 35 mm | `scripts/barwrap.py`: the bar sits on the palm skin (+1 mm), and each finger and the thumb close only until they reach the bar. This is refitted per keyed frame against the real bar, and stops at other parts of the bike. |
| Bike brake/clutch levers 3.7 cm off the grips, in the path of the curl | ride | 3–15 mm | Lever faces removed (926 faces; unreadable at film distance) |
| Desk object offset twice in 01_build (72 m away): the blotter floated as the "desk", the agent's curled fingers hung 1–6 cm below it, and the ink pad floated through her resting right wrist | office | 11–60 mm | Desk restored under its props. Ink pad moved onto the desk. Flatter resting hand, and every desk-hand key settles to a ~1.8 mm gap above whatever lies under it. |
| Rick's lap hands in the blanket (palm 12 mm above one point, curled fingers over the knee slope) | ~1950–2371 | 10–15 mm | Hand moved back along the thigh, flatter pose, settled on the blanket (1.5–2.0 mm gap) |
| Doc stood 5 cm behind the scan counter's front face: right hip and leg inside the counter, hanging hand on its face | ~600–950 (visible ~780–860 in blocking) | whole leg | Standing spot 22 cm in front of the counter. The arm drop after the point is retracted and swung back. |
| Rick's shins and trouser cuffs through the cooler wall; two ice cubes through his shins | garage | 29–42 mm | Cooler widened (0.46 to 0.54 m) and moved 7.6 cm toward the stool; the two cubes hidden |
| Stamp pick-up and put-down: fingers closed through the knob while the hand arrived | ~2130 and ~2200 | 18 mm | The hand arrives and leaves open, 5 cm off the knob |
| **Motion:** once a hidden relocation made a key CONSTANT, every later key of that rig inherited CONSTANT, so Rick and the Doc animated in steps. On the bike Rick slid up to 35 cm against the linearly moving bike between frames (hidden by the every-5th-frame previews). | Rick from ~f365, Doc from ~f470 | — | Keys normalised to BEZIER except the 5 real relocation keys |

## v002 result (every frame for hands; whole body every 3rd frame)
- Cleared (0 penetrating vertices): stamp, desk, cheque, ink pad, scan counter, cooler, ice, bike grips and body on every on-screen ride frame.
- Residual contact at modelling-noise level:
  - the Doc's thumb on the gurney bar, 0.1 mm (f2–3);
  - Rick's wrist on the soft lap blanket, 0.2–0.4 mm.
- Residual, not visible:
  - f364–369, the instant Rick appears on the bike: it is ~20 px tall in the distance, up to 34 mm on 5 frames.
  - f658–663, after the camera has entered the scan room (Rick is out of frame), up to 15 mm.
- Snow flakes that cross a hand are reported by the first test and cleared by the verify pass (flakes, not surfaces).

## Checks on the exact v002 package
- `camcheck.py`: 0 hits.
- Render check: PASS. f112 95 s, f371 59 s, f534 62 s, f1100 62 s, f1510 77 s, f2158 80 s.
- Watched:
  - `review/preview.mp4`: whole film, every 5th frame, with VO and SFX.
  - At every frame: `review/preview_ride_f360-670_everyframe.mp4`, `review/preview_scanroom_f900-960_everyframe.mp4`, `review/preview_stamp_f2100-2210_everyframe.mp4`.
- Packager: image de-dup now requires identical pixels. This package merged only pixel-identical copies (logo .001/.002, Image_0.003). The v001 texture check is CLEAN.
