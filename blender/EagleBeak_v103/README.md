# EagleBeak_v103: C21 "They Rebuilt An Eagle's Broken Beak" (client notes on v102)

Built from the v102 package (branch `claude/c21-eagle-v102`, folder `blender/EagleBeak_v102/`, kept untouched) and the v101 set,
timed directly to the client VO: **frames 1–1735, 60 fps (28.9 s)**. Beats: `TIMING.md`. Render sheet: `SETTINGS.md`. Credits: `CREDITS.md`.
Preview: `preview/EagleBeak_v103_preview.mp4` (540×960, 60 fps, every frame rendered, VO + CC0 SFX + 3–5-word captions).

## Client notes on v102 → what v103 does
1. **Eagle model rejected ("looks like a sketch", head tilted)** → new eagle: "Bald Eagle" by Alauddin_Rabbi, Sketchfab, **CC BY 4.0**
   (credited in `CREDITS.md`). It was not rigged; v103 rigs it (`scripts/rig_v103.py`): root, body, neck ×3, head, jaw, breathing,
   wings L/R, tail, feather-ruffle displacement, new eyeballs with blinking lids. Its **own beak** is split into upper and lower mandible and
   broken with a jagged, capped fracture (`scripts/beak_v103.py`); the prosthetic is the exact complement of that fracture (same cut
   vertices), skinned to the head. The head sits level (rest roll 0; only acted tilts).
2. **Opening** → starts WIDE: the eagle perched on a real branch (its driftwood perch with Poly Haven bark, growing out of a Poly Haven
   dead limb, Poly Haven tree behind) against the approved gradient, alive (breathing, head turns, blinks, wing shifts). The camera pushes in
   from f20 to f48, through the hit at f29.
3. **Mould** → no more "growing from a line". A gloved hand carries a ball of soft putty in (515–548) and **presses** it onto the broken
   front (548–568). Then **both gloved hands, forearms in frame**, **smooth** it back over the stump with their index fingertips (580–628);
   the putty rolls back as a ridge ahead of the fingertips. The mould is a 4.2 mm shell around the stump, rounded off, with a putty material
   (fine-noise bump, soft subsurface).
4. **Ending** → by a river: Poly Haven rocks, a water surface with a moving current, a far bank with rocks and a tree. She stands on her
   driftwood on a boulder (the model's talons are sculpted around that branch, so it comes with her). The trout lies on a rock ledge in front.
   Close-up: she grips a strip between the mandibles, tears it off and swallows it, twice. The fish never scales; the prosthetic stays on.
5. **Kept from v102**: approved gradient (#5CCFF5 → #0E8FCF, composited at exact display values), centred CAD, prosthetic seated with 0 mm
   gap, meat slipping out of the broken front, long-cuff nitrile gloves, every frame rendered at 60 fps, no stamp, no held frames.

## Checks
See the "QA" section at the end (filled in from the final render).

## Rebuild
```
EAGLE103=<eagle103.blend from scripts/prep_eagle103.py> PH_DIR=<folder of Poly Haven 1k blends> VO_MP3=EagleBeak_v103_VO.mp3 \
  blender -b EagleBeak_v101_60fps.blend --python scripts/build_v103.py -- EagleBeak_v103_60fps.blend
```
Poly Haven assets: `blender/pipeline/fetch_polyhaven.py <dir> 1k island_tree_02 dead_tree_trunk_02 boulder_01 namaqualand_boulder_02`.
