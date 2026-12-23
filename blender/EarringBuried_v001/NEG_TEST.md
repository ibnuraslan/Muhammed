# EarringBuried v001: NEG test + gates on the full preview (review/full_v1.mp4, package md5 77be6361)

Watched: all 724 preview frames (540x960, 30 fps) on contact pages, start to finish, plus full-size zooms on every fault found
during the render (8 faults found and fixed across the renders; see STATUS.md).

| NEG symptom (negative/README.md) | Result | Evidence |
|---|---|---|
| Static camera > 1 s / same framing > 2 s | PASS (numeric); 1 visual note | camera_check.py: longest near-static run 0.05 s, 0 two-second windows without a framing change. Note: the S7 section (11.6-14.4 s) is a slow push and reads calmer than the reference. |
| Ball-pit particle clutter | PASS | Fat is packed lobules inside the dermis cap; no free particles and no idle jitter; lobules only move when the back displaces them. |
| Waxy doll skin / painted detail | PASS with a note | Pores, wave wrinkles and roughness breakup read at 540 px in the macros; SSS on; skin warm peach. Saturation 0.52 is above the 0.48 NL-K target. |
| Static end texture | PASS | The last 2 s are a moving pull-back on the back buried in its pocket (the payoff), ending on the frame-1 framing for the loop. |
| Named object without a highlight | PASS | 14 outline events, each on its word (TIMING.md): back x5, earlobe x4, hole, post, stud x2, gold loops. Never two at once. |

## Gates
- `style_check.py review/full_v1.mp4`: **FAIL 3/5**. Saturation 0.53 pass, vivid share 0.44 pass, contrast 0.155 (< 0.185),
  highlights 0.004 pass, brightness 0.50 pass, teal present in 4 % of frames (< 25 %). The teal is structurally rare: the neck sits
  behind the lobe in most framings, so the aqua backdrop shows only in the wide side, the rear macro corners and the end.
- NL-K grade (2 fps over the whole film): luma 129 (target 90-120), p2 23 ok, p98 179 (target 195-220), sd 38.7 (target >= 48),
  clipping 0.16 % ok, colourfulness 55 ok, S 0.52 (target 0.30-0.48). Flat and slightly bright overall.
- `clip_scan.py`: 0 characters in the scene, 0 bad ranges (not applicable: no bodies).
- `clearance_check.py`: 0 frames with the camera within 1.1 cm of skin or hair.
- Captions: fixed style, on the VO word timings (captions.json). VO 24.11 s muxed.
