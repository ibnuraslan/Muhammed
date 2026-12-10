# C13 self-QC, round 3 (the final round): FAIL. Stopped as the director instructed
A fresh reviewer read all 12 pages and zoomed into the key frames. The side-by-side snake crops are in `review/snakes_side_by_side_round3.jpg`.

## Fixed this round
- The needle goes into the forearm skin (271–386).
- Dose 1 reads in a medium close-up.
- The vein section is faster, with cyan Y antibodies catching the venom.
- The golden antibodies read.
- The jar cobra now has a wedge head with eyes, a lip line and an open mouth with a fang on the membrane. It reads only weakly.
- The closing smile reads (2721–2774).

## Still failing (frames)
- **Yard snakes (1631–1671, 1741–1776, 1826–1866):** they still read as poles, a crutch and a plank. Each enters as a near-straight neck from the bottom edge, and at preview size the heads, eyes and fangs don't read.
- **His left hand rests at his crotch** through the yard scene (about 1611–1960), a fault the client has rejected before.
- **The montage ends on a blurred single "0"** (1556–1586), and the man is out of frame at 1511–1546.
- **Map table:** no heads at 2456–2521, then small down-looking faces with arms hanging straight at their sides (2551–2696).
- **Polish:** torso-only framing during the injection, a dark notch at the bottle neck, dose 2 smeared by a fast move, near-lens blood cells (921–946, 2141–2181), the lab vial not glowing, a faint grin at 1936–1961.

## Root cause
The snakes are procedural meshes on my own spine rig. They animate correctly (coil, cock, strike, bite, hold, release, hood, rattle, tongue), but their modelling and texturing don't reach the reference's realistic snake models. Selling the yard bites probably needs a real sculpted or sourced snake model (CC0 preferred, or CC-BY with credit) on the same rig.
