# ESC-001_v201 "Print Every Email Sent in One Day": build status log

## 21:20 UTC, Dec 23 (T+1:10)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet_dec23 BRIEF + SCRIPTS,
  batch3_nl CAST_AND_BRIEF. Director plan written and audited (pass 2 PASS): `blender/director/plans/ESC-001_PLAN.md`.
- No VO yet: timed from the script (2.7 w/s + 0.4 s per break) → frames 1–3979 (TIMING.md).
- MAIN rig extracted from the C27 package (claude/c27-fortyfruit-v201), C32 hair/skin fix applied (scripts/hairfix.py).
- Assets: Sketchfab CC-BY via Objaverse (printer, semi truck, pallet, desk, chair), Poly Haven CC0 (textures, sky, 11 props),
  Natural Earth (PD) for both maps. Freesound CC0 SFX (34 clips, 95 cues on visible sources).
- Film built by `scripts/film.py` (set → props → perf → devices → camera, ~90 s). Four test-sheet rounds (48, 38, 22, 12 frames)
  fixed: lens blockers (hanging lamps, a steel column over the TALLY board, a flipping calendar page, the over-shoulder head),
  empty frames (crane start, printer macro, top-down convoy, dock pull-back), the hook (laptop red-X screen now shown over
  his shoulder), a hidden counter showing early ("0 YEARS"), miniature trucks hidden under the trail, desk dust reading as granite.
- **Preview render started 21:10 UTC**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur, compositor;
  2 workers × 2 threads. Measured ≈ 24 s/frame per worker (≈ 12 s/frame overall) → 1990 frames → **ETA ≈ 04:00 UTC Dec 24**.
- Running alongside: Mixamo-rig limb check (arms/hands vs torso/head/legs, L vs R, hands vs props), every 6th frame.
