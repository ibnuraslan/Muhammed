# FortyFruitTree_v101 (C27 "He Grew 40 Different Fruits On One Tree"), HQ v2 style

- Delivery file: `FortyFruitTree_v101_60fps.blend`: 1080x1920, 60 fps, Cycles (128 adaptive samples + OIDN), frames 1–2370 (39.5 s, timed to the client VO, VO strip packed), with everything packed (85 MB: leaf cards thinned 40%, maps re-encoded, see `src/b4_final.py`; Git LFS is not reachable from the build containers).
- Plan: `blender/director/plans/FortyFruitTree_PLAN.md` (audited). Beat table: `TIMING.md`. Built at script length, then time-warped onto the client VO with `src/b5_retime.py` (anchors in `src/vo_anchors.json`).
- Rebuild from source (assets are downloaded with `pipeline/fetch_polyhaven.py` and `pipeline/find_models.py`, see `CREDITS.md`):
  `b1_base.py` (sky gradient world, sun, lawn, Poly Haven tree, Leo, grade) → `b2_macro.py` (hero plum branch, knife cut, sap,
  MPFB hand with a wrap grip on the knife and a pinch on the bud stalk, tape, x-ray veins, peach branch growth) → `b3_world.py` (other grafts,
  blossom bursts and patches, 40 fruit varieties, soil section with root pulses, Leo, golden hour, baked continuous camera) → `b4_final.py` (final settings, size reduction, pack) → `b5_retime.py` (VO retime + VO strip) → `b6_sunfollow.py` (director review: the sun keys a 3/4 front light from the camera side in every wide shot) → `b7_leaves.py` (brighter canopy in the wides).
- Preview: `src/preview540.py` (540x960, every 2nd frame = 30 fps) and then `pipeline/watch_pages.sh`; captions come from `captions_preview.ass` (preview only).
- Look: sky = the approved radial gradient (#5CCFF5 → #0E8FCF, camera rays only, no clouds); AgX Punchy, sat ×1.28, S-curve, bloom.
