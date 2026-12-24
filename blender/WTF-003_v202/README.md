# WTF-003_v202 — "The Clamp Was Inside Him for 18 Years"
Vertical explainer (1080×1920, 60 fps, Cycles, one continuous camera with whip-pans at set changes), timed to the client VO
(`WTF-003_v202_VO.mp3` = `blender/director/vo/WTF-003_VO.mp3`, 30.67 s). Plan: `blender/director/plans/WTF-003_PLAN.md`.

## Story beats (film frames @ 60 fps)
| Frames | VO | Picture |
|---|---|---|
| 1–273 | When surgeons stitched his abdomen back up after a car accident, they accidentally left… | 1998 OR: SECOND pulls the last stitch tight over the skin window; MAIN asleep (eye tape); a card with a wrecked car pops over his head; SECOND opens his palms; the empty clamp slot pulses red on the tray |
| 274–463 | …a six-inch surgical clamp inside his body. | abdomen cutaway (skin/fat/muscle/peritoneum + intestines): the clamp beside the coils, tick bracket ("six-inch"), outline + ring pop |
| 464–571 | The man recovered | ward: MAIN grins, thumbs-up |
| 572–715 | and went back to living a normal life, completely unaware… | kitchen: mug (DA KRAS FILMS logo), sets it down, pats his belly; hair starts to grey |
| 716–823 | …of what was sitting beside his intestines. | cutaway, low orbit: tarnished clamp beside the coils, a crack forms, intestines glow |
| 824–966 | But when he eventually developed stomach pains, | kitchen at 54 (grey): bends at the hips, hand on the belly, red pain ring |
| 967–1145 | doctors scanned his abdomen and discovered… | 2016 OR: gantry rolls over his abdomen (laser line); OLDER at the boom monitor as the radiograph with the clamp builds |
| 1146–1307 | …the metal clamp had already partially broken apart inside him. | cutaway macro: the clamp splits in two, red outline + break ring |
| 1308–1472 | It took surgeons three hours to remove it. | OLDER + SECOND operate, the wall clock races 3 hours; OLDER lowers the handle piece into the kidney dish beside the jaws |
| 1473–1661 | He was 54 years old by then, and the accident… | ward at 54: MAIN with the dish on the bedside cabinet (DA KRAS FILMS logo) |
| 1662–1860 | …that put him on the operating table had happened 18 years earlier. | back to 1998: the stitch again, the whole clamp on the tray, ending on the frame-1 composition |

Cast: MAIN = the man (lead, every beat; AGE value greys hair 36 → 54), SECOND = 1998 surgeon / 2016 assistant, OLDER = 2016 lead surgeon.

## Build
`scripts/prep.py` (SUR-001 v201 file → base: sets + cast, animation stripped) → `scripts/film.py` (+ `perf.py`, `devices.py`,
`camera.py`) → `scripts/package.py`. Monitor graphics: `scripts/make_tex.py`. Captions `scripts/captions.py`, SFX `scripts/mix_sfx.py`,
preview `render_range.sh` + `scripts/assemble_segments.sh`. Assets: CREDITS.md. Settings and logo frames: SETTINGS.md.

## Checks
- Cast-rig limb check (arm/hand vs torso/head/legs, left vs right arm, in frustum): MAIN 0 (step 12), SECOND 0 (step 12), OLDER 0
  (step 4, after the S10 fix) → `checks/limb_*.json`.
- Camera path ray check (blockers within 25 cm) on the re-staged scanner/monitor beat: 0.
- Seating / natural posture: nobody sits or kneels (MAIN lies on the table/bed or stands behind the island; bends at the hips).
- Package: 94.0 MB, factory-startup load OK, 0 libraries, every image + the VO packed.
