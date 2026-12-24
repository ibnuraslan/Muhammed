# ESC-002_v202: director review fixes (review of the v201 preview, Dec 24: FAIL)
Source version `ESC-002_v201` is untouched. Fixes (scripts in `scripts/`, same build chain as v201):
1. **Sky (director rule):** camera rays now see a clean aqua sky (#2CD3D9 zenith/edges, #B8D8E0 horizon glow, no clouds); the scene
   lighting/reflections keep the HDRI, so frames without visible sky are pixel-identical to v201. All cloud cards removed.
   The two sky climbs re-aimed so no frame is bare sky (skylight climb looks back down at the roof; the sky chain rises over the town).
2. **Near-empty frames:** the wire shot (0:05–0:06.25) is now over MAIN's shoulder as he follows the tip die → capstan; the whip at
   ~0:22.5 lands on the pitch and stands (not sky); the 1 cm tray macro (~0:29.75) arrives early and holds (no blurred travel).
3. **Earth-line hold (0:12.5–0:14.5):** the camera now travels along the line.
4. **Ending:** MAIN's reaction (smile, raised brow) beside the logo flange fills the last 2 s before the credit card.
- Re-render list computed, not guessed: per-frame camera diff v201→v202 (463 frames) ∪ frames whose camera sees sky (ray test,
  490) ∪ the old cloud-card ranges (55) ∪ the new ending → 742 of 1371 preview frames; the other 629 are the watched v201 frames.
- Render started 09:05 UTC (2 workers × 2 threads), ETA ≈11:50 UTC; then watch, assemble, push the v202 preview + 2K.
