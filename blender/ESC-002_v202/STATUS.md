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

## 09:48 UTC
- Watched the first re-rendered pages (f271–577). More fixes: the over-shoulder wire shot drifted MAIN out of frame (rail only again)
  → MAIN held framed left throughout; the space shot opened skimming Earth's cloud layer (read as a cloudy sky = the flagged
  0:09.25–10 frames) → it opens at orbit distance, and both Earth dives now stop above the cloud layer; the climb routed further
  from the pulley. Packed file updated; re-render list recomputed (camera diff + sky test): 777 frames, workers restarted 09:46,
  ETA ≈12:40 UTC.

## 11:22 UTC
- Watched re-rendered pages f925–1937: aqua sky (no clouds) over every stadium shot; the crane/town reveal and the old sky-only frame
  (~0:22.5) now keep the pitch in frame; lap, "IT FITS!", cutter, sky chain read. Still faulty: the 1 cm tray close-up (~0:29.75) was
  soft (f/11 at 0.4 m = ±1 cm focus) → re-staged at 0.6 m, 40 mm, f/16: tray + piece sharp (test frames). Packed file updated;
  f1735–1879 (73 frames, camera diff) queued after the current pass. 1051/1371 frames valid; ETA ≈12:45 UTC.

## 15:05 UTC: v202 COMPLETE (director re-review pending)
- Further fixes found while watching: the Earth-line hold re-staged as a dolly toward Earth; the first space sequence relit (the
  camera sat in the terminator plane = a half-dark Earth, also present in v201) and fully re-rendered.
- All 1371 preview frames present; 4 lossless segments; `ESC-002_v202_preview.mp4` (47.7 s) + `ESC-002_v202_2K.mp4` (76 MB).
  Watched the re-rendered pages + the assembled video at 2 fps; style_check PASS 5/5; audio peak −6.5 dBFS.
- A direct reply to the director session was refused by the platform earlier (elevated session); the report is this file + README.md.
