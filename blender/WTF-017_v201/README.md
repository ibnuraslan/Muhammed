# WTF-017_v201 "The Man Hidden Inside a Roman Jar for 1,600 Years"

Vertical explainer, 1080×1920, 60 fps, Cycles, one continuous camera, timed to the client VO (35.4 s; transcript = script, 102 words).
Plan: `blender/director/plans/WTF-017_PLAN.md` (audited). Build: `scripts/film.py` (set → skel → story → cast → devices → camera, ~1 min
from the MAIN rig + the asset folder), packaging `scripts/package.py`. See SETTINGS.md (frame range 1–2140, render settings) and CREDITS.md.

## Story on screen
- S1 hook (f1): MAIN (our main man, the lead archaeologist) mid-stroke with his brush on the terracotta shoulder of a jar half
  buried in soil, sunlit face, aqua sky; the camera cranes back over the Roman ruins (stone + brick walls, mosaic, columns, the
  DA KRAS FILMS finds crate on the rim).
- S2 "a massive clay jar": the soil mound drops away, the whole dolium is revealed beside MAIN (cyan ring).
- S3 "wine and olive oil": whip to a broken sister jar; MAIN points at the purple wine band and the amber oil ring (rings).
- S4 "inside it was a human skeleton": MAIN pushes the heavy lid off with a flat palm; it slides off and lands on a sandbag; the
  camera cranes over the mouth: the skeleton curled on its side on an ash layer (cream ring; cyan pulse on "asleep").
- S5 "blackened walls, melted glass, burnt animal bones": orbit; MAIN points at the soot wall, the melted green glass (glint) and
  the charred bones (rings).
- S6 "ashes underneath his skeleton": high over the mouth, the brush points at the ash (silver ring); an ash puff carries the camera
  into the past.
- S7–S8 the past: tall sooty walls, flames in the doorway and on the wall tops, fire light, embers, ash footprints leading to the
  closed jar (warm trail rings), "trying to hide" from a low view behind a fallen block (pulse on the lid seam). Bright aqua sky.
- S9 "survivors rebuilt over the ruins": fire out, walls drop to ruin height, soil fills over the jar, new tile rows slide in, new
  wall courses settle (cyan sweep on the new floor edge).
- S10 "still inside": the front half drops away → museum-style section: the jar cut (capped clay faces) in the soil under the new
  floor, the skeleton inside (ring pulse).
- S11 "1,600 years": three strata stack on top while the sun sweeps; push in on the body (cream ring), floor line (cyan); whip back
  up to MAIN brushing the jar: the last frame ≈ frame 1 (loop).

## Checks (on the built / packed file)
- Limb check (`scripts/rig_limb_check.py`, every 5th frame, MAIN arms vs torso/legs/each other, hands vs jar halves, lid, sister jar,
  mound): **0 hits** (after the lid-push fix: elbow pole raised, MAIN 13 cm closer, lean reduced).
- Brush contact: bristle tip solved onto the jar surface every 4 frames in the strokes (max error < 2 mm).
- Full-res (1080×1920) hand crops f1, f31, f490, f870, f1120, f2131: brush in a closed fist grip, flat palm on the lid, natural point.
- Style gate (`blender/style/style_check.py`): **PASS 4/5** (saturation 0.56, vivid 0.48, contrast 0.192, teal frames 40 %).
- Package: opens with `--factory-startup`, 0 unpacked images, no libraries, FilmCam, 1080×1920, 60 fps, 1–2140, VO strip present.

## Known limits
- The past and section beats (f1216–2106) have no person on purpose (plan); MAIN is on screen ≈ 57 % of the film.
- The skeleton is a game-ready CC-BY model re-posed by script; in the section view a few bones and the ash disc sit slightly in
  front of the cut plane (reads as a diorama).
- Flames are emissive cards (no volumes, for render time); the section reveal has ≈ 0.3 s where the dropping front half shows a
  sliver of sky below the trench.
