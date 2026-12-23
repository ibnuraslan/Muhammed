# FIC-005 "The Museum That Displays Things Before They Exist" v201: build status

Script: blender/briefs/sheet_dec23/SCRIPTS.md (FIC-005, 137 words). Brief: sheet_dec23/BRIEF.md + batch3_nl/CAST_AND_BRIEF.md.
Plan: blender/director/plans/FIC005_MuseumFuture_PLAN.md (audited, pass 2 PASS).

## 20:40 UTC, Dec 23
- No VO yet: timed from the script (2.7 words/s + 0.4 s per sentence break, VO start 0.30 s) → `TIMING.json`; speech ends 58.24 s,
  film f1–3570 @ 60 fps. Retime with retime_to_vo.py when blender/director/vo/FIC-005_VO.mp3 lands.
- Cast: MAIN = the museum employee (lead, ~74% screen). His staff tee carries a stitched name; I use **LEO** (the cast sheet's name
  for MAIN, 01_LEO_HARTLEY) instead of the plan's placeholder "SAM". OLDER = curator. SECOND (recoloured) = paramedic. YOUNG is not
  ready on cast-nl-rigs, so visitors use WOMAN/SECOND/MAIN-copy extras.
- Rigs pulled: MAIN (extracted from the packed C27 file, with the C32 hair fix), OLDER, WOMAN, SECOND (claude/cast-nl-rigs).
- Sets: `scripts/set_museum.py`: skylit gallery hall (teal plaster, terrazzo, plinth vitrines, phone 2041 / newspaper / trophy,
  Poly Haven statues and plants, logo banners), the frosted locked case, the empty case, the day screen, alarms, the collapsing display
  tower and the sunny back lot with the burn barrel. Texts: `scripts/make_ui.py`. First set test renders look right.
- Blender 5.2.2 was not installed in this container; installed it to /opt/blender.
- Next: the performance + camera stages, then test sheets, then the 540×960 preview. No render timing yet.

## 23:05 UTC, Dec 23
- Full film builds end to end in ~6 min (`scripts/film.py`: f_setup → f_perf → f_cam → f_final): 15 shots, 27 camera framings
  with short whip joins, 12 baked visitors, 6 animated actors (Leo, curator, paramedic ×2, two runners).
- Three test-sheet rounds (first/middle/last frame of every framing) found and fixed: stale pivot parenting (trophy cup, display
  tower and door were off-screen), mirrored day screens and posters, the chest stitch decal sitting at the hip, glass shards
  standing upright, inverted head-turn sign, the paramedic hoodie not recoloured, limbs flung on stance jumps (hold keys added),
  a visitor's hand in the phone close-up, framings that showed only a wall (f1040, f1356, f2347, f3118, f3352).
- SFX: 22 CC0 Freesound clips, ~70 cues tied to visible actions (`scripts/mix_sfx.py`). Captions: 52 chunks of 2–4 words in the
  client style (pseudo word timings from the script until the VO lands).
- **Preview render started 22:50 UTC** (540×960, odd frames = 30 fps, 4 spp + OIDN). Measured **9–10 s/frame** with the checks
  sharing the CPU → 1785 frames ≈ **4.7 h, ETA ≈ 03:40 UTC**.
- Checks running: rig_limb_check (Main/Older/Second), body_prop_cross.
