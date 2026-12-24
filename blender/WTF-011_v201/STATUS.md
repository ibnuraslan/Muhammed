# WTF-011_v201 (He Built a Secret Apartment Under Their House): build status log

## 00:15 UTC, Dec 24 (T+0:47)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23/BRIEF.md + WTF_SCRIPTS.md, batch3_nl/CAST_AND_BRIEF.md (split rendering).
- VO: the first `WTF-011_VO.mp3` was WTF-012's (transcribed: brain cells / Doom), as the director confirmed. The real WTF-011 VO
  (commit 9977117d, 34.69 s) transcribes word for word to the script (103 words, speech 0.00-34.18 s). Built straight to it:
  beat frames = 1 + round(word time x 60), film frames 1-2172. **Flag:** that file is byte-identical (md5 ed8b3aca...) to the
  repo's `WTF-010_VO.mp3`, so the WTF-010 slot may hold the wrong recording; worth checking WTF-010.
- Director plan (visual-storytelling-director, audit PASS on pass 2): `blender/director/plans/WTF-011_PLAN.md`, 20 beats.
- Cast (3 rigs): MAIN = the squatter (lead, ~60%); OLDER = the neighbour at the side fence (phone call); WOMAN = the mother upstairs
  (bill, talks through the floor). Police = flashlight beams through the hatch + red/blue light wash (no officer rigs). The daughter
  is implied by the crayon "dad, mom, little girl" drawing (in the front window and on the living-room wall) and the toy duck.
- Deviations from the plan (rules win): no screen-overlay logo (the DA KRAS FILMS print is on a moving box in the den, the last
  1.5 s); no readable text (the phone shows a call icon, the bill a bolt + rising bars, the calendar coloured month headers + red Xs);
  no cruiser (no free asset fetched in time; the police lights wash over the neighbour instead); the meter box became the family's
  wall socket upstairs (the orange cable is plugged into it and runs down through the floor).
- Set: one cut-away house (Poly Haven CC0 models/textures): yellow siding, brick foundation with the hatch, front yard + neighbour's
  yard with a picket side fence; upstairs living room; the dug-out den (TV stack, consoles, kitchenette, string lights, bulbs, bed,
  calendar). The +X side is open in section (side wall shown only for the exterior shots; a den side wall only while the camera is inside).
- Build: `scripts/film.py` (f_setup, f_perf, f_dev, f_cam) builds the film in ~70 s. 3 test-sheet rounds + hand close-ups fixed:
  lawn through the den floor, the Poly Haven shrub clusters (9 m spread) leaking into the den and the hatch push, the camera through the
  kitchen counter and the floor slab, the drawing behind the wall, OLDER's phone floating (bake reference), his hands above the rail,
  the risky shrug arm (now shoulders + head only).
- Measured: ~7.5 s/frame at 540x960, 3 spp, 4 threads.
- **SPLIT RENDERING:** packed .blend (177.9 MB, 2 parts + sha256), `render_range.sh`, `RENDER_READY.md` pushed. This session renders
  range 1 (1-543) now; ranges 2-4 are for helper sessions.

## 00:40 UTC
- Watching range 1 as it rendered: the hook had OLDER in profile (head yaw too far toward the house, eye hidden by the glasses), dark
  stubble strands on his jaw from the `vis_O` / `surprised` shape keys, and a dim brick background. Fixed: head yaw 0-12 deg (he still
  looks at the house), camera 3/4 front, OLDER's expressions use `vis_A` / `vis_E` only, neighbour's house in mint siding.
  Re-packaged (same frame range and settings, new sha256); range 1 restarted from scratch. Limb checks (every 10th frame, on camera):
  MAIN 0, OLDER 0, WOMAN 0.
