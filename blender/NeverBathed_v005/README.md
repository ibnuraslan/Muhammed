# NeverBathed_v005 (B31): v004 + matted hair and beard (director note)

**Status: READY (signed off by the director on commit 8657176, md5 bb1cabe66203f5c130ccd78cce60d771; texture check CLEAN).** No render has been submitted. `../NeverBathed_v004/` is untouched.

v005 is v004 with the director's notes on ee76402 applied. Everything else is unchanged: the same VO, the same
frames **1–1728**, `beats.json`, the one-camera path, the look, the garments and the logo placements.

```
Render check: PASS
  file            NeverBathed_v005_60fps.blend  (46 MB, md5 bb1cabe66203f5c130ccd78cce60d771)
  opens           blender --factory-startup -b: no errors, no missing files, 0 libraries, all images + VO packed
  scene           camera CAM (the only camera, no camera markers), 1080x1920 @ 100 %, 60 fps, frames 1-1728,
                  Cycles 24 spp adaptive 0.05 + OIDN, PNG to //render/NeverBathed_v005_, VO strip present
  test frames     1 / 864 / 1158 / 1728 rendered full-res from this file: none black, empty or pink
  worst frame     1158 (beard close-up): 77.4 s on 4 CPU cores; limit 120 s
  finger scan     every frame 1-1728: 0 fingertips inside any surface (the new hair and beard included);
                  1195 fingertip contacts at 0-3 mm
  person on screen longest stretch without a person 0.15 s (limit 0.7 s)
  whips / flashes whips 0.23 s, white flashes 0.17 s; time warp none
```

## Changes from v004
1. **Hair and beard.** The v004 hair and beard were about 8,000 thin, stiff, white strands, which read as straw or
   a broom head. They are replaced by solid clump meshes (`scripts/06_hair_clumps.py`):
   - 250 hair clumps and 170 beard clumps, built from the old strand roots;
   - each clump is a tapered, slightly flat lock that is longer than the old strands;
   - the locks are matted, dirty grey-brown, darker at the roots, with fine strand grooves;
   - the hair falls down the sides and back and is swept off the face; the beard hangs dense over the chest;
   - every lock is pushed clear of the head, face, neck and chest.

   Gravity follows the head. In every shot where his head is bowed or tilted by more than 14°, a shape key
   re-grows the locks under that shot's real gravity, keyed for that shot only (pit, roadkill, dung cakes, fire,
   the singe close-up). The tilt is capped at 50° so the hair never curtains the face. The switch between shapes
   happens inside the whip at the shot change.

   In the bath (10b) the villager's hands rest on the hermit's shoulders. That shot's shape keeps every lock clear
   of the hands, so the finger scan stays at 0.

   The solid locks render faster than the strands did: frame 1158 went from 90.6 s to 77.4 s.
2. **Dark nails.** The old-skin texture paints the nails almost black. The nails now mix to a clean pale colour
   through a mask built from the body's own `fingernails` vertex group. The same texture also darkens the
   fingertip pads (for example 1264–1322); that is not a trivial fix, so it is left as it is, as the note allowed.
3. **Fix of a v004 regression found while watching.** In v004, `05_review_fixes.py` made the road ground 3× bigger
   for the 6a horizon. The enlarged ground reached into the village and buried the 1a clay pots and floor, frames
   1–84 (**this is in the v004 package `36e0bb5`**). In v005 the road ground is only enlarged during 6a (756–845)
   (`scripts/07_ground_fix.py`). The pots and the floor are back, and the 6a horizon stays clean.

## Files
- `NeverBathed_v005_60fps.blend`: the farm package. `NeverBathed_v005_VO.mp3`: the client VO.
- `beats.json`, `SETTINGS.md` (measured frame times, logo frames), `CREDITS.md`.
- `review/preview.mp4`: the full moving preview with VO, every 5th frame, from this exact file. Every frame changed,
  so the whole film was re-previewed. `review/pages/p01–p07.jpg`: all seven pages were watched.
- `review/hair_v005_closeups.jpg`: 360×640 stills of the new hair at 264, 321, 801, 1136, 1421, 1496 and 1584.
- `review/finger_scan.json`, `review/person_check.json`, `review/hand_closeups/`: 49 contact close-ups.
- `scripts/`: run on the v004 package in this order:
  1. `06_hair_clumps.py`
  2. `07_ground_fix.py`
  3. `pipeline/package_for_farm.py`

  The checks are `../NeverBathed_v004/scripts/finger_scan.py` and `person_check.py`.

## Known items
- On the crown, in the close-ups (1106–1211), the locks lie as a woven mat with a few dark gaps between them.
- The fingertip pads are darkened by the old-skin texture (see 2 above).
- From v004 and unchanged: the hare in 6a is a smooth tan shape; 5b is a 1.5 s lying shot with a slow crane; in 2b
  and 3a the lane-crate logo is partly at the frame edge.
