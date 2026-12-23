# FIC-003_v201 "The Astronaut Who Found a Suburb Floating in Space": build status log

## 20:30 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, sheet_dec23/BRIEF + SCRIPTS, batch3_nl/CAST_AND_BRIEF.
- Director plan written and self-audited (pass 2 PASS): `blender/director/plans/AstronautSuburb_PLAN.md`
  (19 shots, 18 beats, MAIN = astronaut lead ~73%, WOMAN = mother ~13%, ~56% close-ups). No VO yet: timed from the script
  (2.7 words/s + 0.4 s per sentence break) → 55.5 s, f1–3331. Retime with retime_to_vo.py when the VO lands.
- Blender 5.2.2 installed. MAIN rig extracted from the packed C27 file; WOMAN rig from claude/cast-nl-rigs (READY).
- Assets: Poly Haven CC0 (interior props, textures, HDRI), Sketchfab CC-BY via the Objaverse mirror (ISS, houses, cars,
  mailboxes, CRT TV), Earth = NASA Blue Marble (public domain).
- Building first: the EVA suit overlay on MAIN (top build risk #1). No render timing measured yet.

## 22:10 UTC (T+2:05)
- EVA suit overlay on MAIN works (`scripts/suit.py`): inflated copies of his tee/trousers/shoes + arm/hand skin bound to his
  armature (follow every pose), white ripstop fabric, metal neck ring + collar, clear bubble helmet (transparent + rim-only
  gloss, no shadows: the face reads), detailed backpack, chest unit, wrist cuffs. Test sheet: `review/suit_sheet.jpg`.
- Sets built (`scripts/set.py`, ~80 s): NASA Blue Marble Earth + clouds + atmosphere rim, stars, sun; CC-BY ISS + hero
  module (MLI, handrails); 9 floating suburban lots + the MINT house (hollowed ground floor = real teal interior: dining
  table with pot/plates/food, sofa, armchair, TV cabinet, sideboard, plants, rug; picture window looks at the station);
  the CHILDHOOD home (house5 recoloured yellow, new teal door, porch light, warm hall, porch key light). Station dissolve and
  home build-up are shader node groups keyed by scene props (no Scene Time). `review/set_sheet.jpg`.
- Photo textures rendered from our cast (YOUNG/OLDER/SECOND headshots → vintage prints; family photo = MAIN + YOUNG in front
  of the yellow home, "JUL 15" stamp), cuff display "JUL 14", 1997 TV news + ticker, MISSING tags. `review/tex.jpg`.
- Next: film.py (MAIN performance, camera, devices), then the preview render.
