# WTF-017_v204 "The Man Hidden Inside a Roman Jar for 1,600 Years"

**v204 = director review fixes on v203 (v203 kept untouched).** MAIN is on screen as the narrator through the past (beside the jar,
reacting to the fire and footprints, pointing at the jar) and stands on the rebuilt floor right above the skeleton ("unaware that a man
was still inside"); the "1,600 years" section is one continuous push; the film now ends with a 2 s moving shot of MAIN brushing (frames
2141–2260) under a translucent credits band instead of a cyan card. Re-rendered only f1217–1599, f1687–1789 and f1847–2259.

**v203 = director review fixes on v202 (v202 kept untouched).** Only f1521–1899 re-rendered: "after the fire" is a close push-in on
the jar (fire glow), the section opens on the jar in close-up, and the camera keeps moving in onto the skeleton through "survivors
rebuilt / over the ruins / unaware that a man was still inside", then pulls back for the 1,600-years strata. Every other frame is the v202 frame.

**v202 = director review fixes on v201 (v201 kept untouched).** Only the affected frames were re-rendered (see STATUS.md):
f1171–1249 (no lens orbs, sharp pull-back), f1561–1731 (rebuild shown in the section with the jar in frame), f1849–1945 and f2075
(re-rendered so the section lighting matches the helper-rendered section frames; see STATUS.md). Every other frame is the v201 frame.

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
- S6 "ashes underneath his skeleton": a steep look into the jar (skeleton + silver ring on the ash, MAIN over the far rim); the camera
  pulls back to a sharp wide on the jar and the scene jumps to the past on the same jar (v202: no ash-puff cards).
- S7–S8 the past: tall sooty walls, flames in the doorway and on the wall tops, fire light, embers, ash footprints leading to the
  closed jar (warm trail rings), "trying to hide" from a low view behind a fallen block (pulse on the lid seam). Bright aqua sky.
- S9 "survivors rebuilt over the ruins" (v202): fire out; at f1600 the front half drops away into a museum-style section, and the
  rebuild plays in the section with the cut jar always in frame: four soil layers settle around the jar, new tile rows slide in on
  top, new wall courses settle (cyan sweep along the new floor edge).
- S10 "still inside": crane down the section: the jar cut (capped clay faces) in the soil under the new floor, the skeleton inside.
- S11 "1,600 years": three strata stack on top while the sun sweeps; push in on the body (cream ring), floor line (cyan); whip back
  up to MAIN brushing the jar: the last frame ≈ frame 1 (loop).

## Checks (on the built / packed file)
- Limb check (`scripts/rig_limb_check.py`, every 5th frame, MAIN arms vs torso/legs/each other, hands vs jar halves, lid, sister jar,
  mound): **0 hits** (after the lid-push fix: elbow pole raised, MAIN 13 cm closer, lean reduced).
- Brush contact: bristle tip solved onto the jar surface every 4 frames in the strokes (max error < 2 mm).
- Full-res (1080×1920) hand crops f1, f31, f490, f870, f1120, f2131: brush in a closed fist grip, flat palm on the lid, natural point.
- Style gate (`blender/style/style_check.py`): **PASS 4/5** (saturation 0.56, vivid 0.48, contrast 0.192, teal frames 40 %).
- Package: opens with `--factory-startup`, 0 unpacked images, no libraries, FilmCam, 1080×1920, 60 fps, 1–2140, VO strip present.

## Preview (v201 watched every frame; v202 changed spans watched every frame in the assembled preview)
`WTF-017_v204_preview.mp4` (540×960, 30 fps, 37.67 s = film 35.67 s + 2 s CC-BY end card; VO + SFX + captions; audio peak
−6.6 dBFS, no room tone or bed), `WTF-017_v204_2K.mp4` (1440×2560, 78.7 MB). Built by `scripts/assemble_final.sh` from the
lossless segments in `segments/` (Git LFS) + the re-rendered fix frames, `scripts/captions.py` and `scripts/mix_sfx.py`.
Split rendering: this session rendered 1–535 and 537–803 and the fix frames; helper sessions rendered 805–1071, 871–1041 (fix),
1073–1607 and 1609–2140. Every segment and the assembled preview were watched frame by frame (contact pages of every preview frame).
Style gate on the v204 preview: **PASS 5/5**; audio peak −6.5 dBFS. v204 assembly: `scripts/assemble_v204.sh` (v203 lossless master + `segments/seg_v204_fixes.mkv`, 451 frames incl. the end shot 2141–2259, list in `segments/seg_v204_fixes_frames.txt`).

## Known limits
- The past and section beats (f1216–2106) have no person on purpose (plan); MAIN is on screen ≈ 57 % of the film.
- The skeleton is a game-ready CC-BY model re-posed by script; in the section view a few bones and the ash disc sit slightly in
  front of the cut plane (reads as a diorama).
- Flames are emissive cards (no volumes, for render time); embers are tiny at preview size.
- Rings fade in/out over one preview frame each, so their first/last visible frame is a dim ring (not black).
- Hairline dark seams for a few frames at the edge of each stratum as it settles, and thin seams between the soil layers while they
  settle (f1606–1699); the front half visibly drops away for ≈ 0.25 s at f1600.
- The top-down skeleton shot (f557–770) and the past/section beats have no MAIN in frame by design (MAIN ≈ 55 % of the film).

## Render check: PASS
The packed file opened with `--factory-startup` rendered frame 1 at the final settings (1080×1920, 64 spp adaptive, motion blur):
4 min 14 s on the 4-core cloud CPU; clean hand and brush contact, sharp textures. v202: every re-rendered frame came from `WTF-017_v204_60fps.blend`; untouched frames rendered from it match the v201 frames.
