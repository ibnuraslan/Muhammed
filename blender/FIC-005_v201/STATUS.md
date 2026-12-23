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
