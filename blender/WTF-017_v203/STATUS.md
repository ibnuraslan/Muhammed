# WTF-017_v203: director review fixes on v202 (v202 kept untouched)

## 13:20 UTC, Dec 24
Director review of v202: FAIL (small). Fixed, re-rendering only the affected frames from `WTF-017_v203_60fps.blend`:
- **0:25.5–27.25 "after the fire" (jar tiny in an empty room):** the camera now pushes in close on the jar in the burning room (fire glow on
  the walls behind it) and stays close as the front half drops away into the section.
- **0:28.5–31 cross-section (near-static wide, tiny skeleton window):** the section starts in close-up on the cut jar (soil layers
  settling around it, tiles landing on top) and the camera keeps moving in onto the skeleton until the pull-back for the strata.
- MAIN is not in these past/section beats (no character exists in the past by design); the jar and skeleton fill the frame instead.
- The camera keeps the exact v202 path outside f1522–1898 (verified per frame); one merged window with 14-frame blends at its ends.
  Re-rendered: f1521–1899 (odd preview frames, 190).
- Found while watching the v203 fix frames: in the close section shots the unlit jar interior was near-black (≈ 96 % of the top-centre
  of the frame under 20/255 at f1801). The light inside the jar is ramped up only inside the window (f1690–1712 up, f1878–1898 back
  down), so the interior reads warm terracotta (now 12 %). The soil layers now rise from below, set 4 mm back (no dark underside, no
  coplanar seam). f1601–1899 re-rendered from the final v203 package; f1521–1599 unchanged by this (f1561 bit-identical).
- The worker restarted mid-render (112/190 frames done); the two in-progress frames were discarded and the rest rendered from the same
  package; all 190 PNGs verified. v203 preview assembled (`scripts/assemble_v203.sh`), the changed span f1589–1911 watched frame by
  frame; style PASS 5/5, audio peak −6.5 dBFS. Known: f1633–1635 show the shaded trench above the not-yet-arrived top soil layer (0.07 s).
