# ESC-003 v201 "Pour One Year of Human Urine Over Manhattan": build status log

## 21:25 UTC, Dec 23 2026
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, STYLE_ANIMATED, FINAL_PACKAGES, the sheet_dec23 BRIEF + SCRIPTS, batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC003_PLAN.md` (f1-5916, 98.6 s, MAIN ~58% screen).
- No VO yet: timed from the script at 2.7 words/s + 0.4 s per sentence break (TIMING.md). Retime with retime_to_vo.py when
  `blender/director/vo/ESC-003_VO.mp3` lands.
- MAIN rig extracted from the C27 package (claude/c27-fortyfruit-v201), C32 hair/skin fix applied at append (scripts/hairfix.py).
- Assets: 13 free Sketchfab CC-BY models (ESB, NYC buildings, taxi, bus, traffic lights, hydrant, manhole, RIB boat) + Poly Haven CC0
  textures/HDRI (CREDITS.md). Procedural: the island city (30k buildings, window-grid shader), the 500 m wall, the yellow sea, panels.
- Taste: nobody is ever shown urinating; the liquid is a clean stylised amber "yellow sea"; MAIN never enters it (the dive is a panel diagram).
- Build: `scripts/set.py` (sets, 10 s) -> `scripts/film.py` (+ film_devices.py, film_camera.py; 25 s). One float level(f) drives the sea,
  the boat, the counter pill and the gauge rings.
- 8 test-sheet rounds fixed: boat lost its import scale (MAIN floated on the sea), MAIN seated on the outboard motors, dark/milky grade,
  the roof deck seen from below as a floating plate, empty-sky transfer at S14 (now a horizon whip), MAIN out of frame in S2/S9/S12,
  the S4 wall-vs-ESB comparison (now from above the ESB with the wall rising behind it), static 7 s pool hold (now moving), deck halo.
- **Preview render started 21:24** (540x960, every 2nd frame = 30 fps, 4 spp + OIDN, motion blur, 2 workers x 2 threads).
  Measured ~7-9 s/frame per worker at this size on test frames -> ~2958 frames -> ETA ~03:30-04:30 UTC.
