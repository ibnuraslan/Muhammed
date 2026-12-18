# EagleBeak_v103: C21 "They Rebuilt An Eagle's Broken Beak" (client notes on v102)

Built from the v102 package (branch `claude/c21-eagle-v102`, folder `blender/EagleBeak_v102/`, kept untouched) and the v101 set,
timed directly to the client VO: **frames 1–1735, 60 fps (28.9 s)**. Beats: `TIMING.md`. Render sheet: `SETTINGS.md`. Credits: `CREDITS.md`.
Preview: `preview/EagleBeak_v103_preview.mp4` (540×960, 60 fps, every frame rendered, VO + CC0 SFX + 3–5-word captions).

## Client notes on v102 → what v103 does
Later rounds on v103 (look sheets): sky colours measured from the client's reference (#2CD3D9 → #B8D8E0); S1 a full leafy tree
with land to the horizon; S9 a natural river with banks, reeds, foam and a tree line; a smooth keratin beak; the model's painted eyes
inpainted out; an opaque white feather coat (no specks); varied camera sides and arcs in every shot; a padded perch block in the clinic.

1. **Eagle model rejected ("looks like a sketch", head tilted)** → new eagle: "Bald Eagle" by Alauddin_Rabbi, Sketchfab, **CC BY 4.0**
   (credited in `CREDITS.md`). It was not rigged; v103 rigs it (`scripts/rig_v103.py`): root, body, neck ×3, head, jaw, breathing,
   wings L/R, tail, feather-ruffle displacement, new eyeballs with blinking lids. Its **own beak** is split into upper and lower mandible and
   broken with a jagged, capped fracture (`scripts/beak_v103.py`); the prosthetic is the exact complement of that fracture (same cut
   vertices), skinned to the head. The head sits level (rest roll 0; only acted tilts).
2. **Opening** → starts WIDE (3/4 front): the eagle perched ~6.5 m up at the edge of a full leafy tree (Poly Haven island_tree_02) on a thick
   limb, green land with trees running to a hazy horizon, sky only above it. Alive (breathing, head turns, blinks, wing shifts). The camera
   pushes in from f20 to a front-3/4 close-up on the hit at f29, then arcs round to the broken beak.
3. **Mould** → no more "growing from a line". A gloved hand carries a ball of soft putty in (515–548) and **presses** it onto the broken
   front (548–568). Then **both gloved hands, forearms in frame**, **smooth** it back over the stump with their index fingertips (580–628);
   the putty rolls back as a ridge ahead of the fingertips. The mould is a 4.2 mm shell around the stump, rounded off, with a putty material
   (fine-noise bump, soft subsurface).
4. **Ending** → by a river (high wide → low front 3/4 → fish-side close-ups): green-brown water with flow ripples, HDRI reflections and
   foam rings at the rocks; sloped banks with pebbles, mud, reeds, stones, bushes and trees; a tree line on the hills. She stands on her
   driftwood on a boulder standing in the water (the model's talons are sculpted around that branch). The trout (matte olive/silver skin)
   lies on a rock ledge in front. She grips a strip between the mandibles, tears it off and swallows it, twice. The fish never scales; the
   prosthetic stays on.
5. **Kept from v102**: sky gradient composited at exact display values (now the client's #2CD3D9 → #B8D8E0), centred CAD, prosthetic seated with 0 mm
   gap, meat slipping out of the broken front, long-cuff nitrile gloves, every frame rendered at 60 fps, no stamp, no held frames.

## Checks (final file, every frame)
- **Watched** start to finish on contact pages of every 5th frame of the delivered preview (and moving clips of S9).
- **Preview**: 1735 frames, 540×960, 60 fps CFR, 28.92 s, VO + 27 CC0 SFX cues (river bed in S9) + 3–5-word captions.
  mpdecimate: **0** dropped/duplicate frames, both on the raw frames and on the delivered MP4. Frame stamp off.
- **Style check** (`blender/style/style_check.py`): PASS 5/5 (saturation 0.394, vivid 0.433, contrast 0.205, highlights 0.119, cool sky 90 %).
- **Contact QA** (`scripts/contact_qa_v103.py`; the model's beak pieces are open shells, so they are capped before the ray-parity test):
  - prosthetic seat gap: **0 mm**; meat: 0.
  - gloves: no vertex inside the beak; the fingertips press into the soft putty by ≤ 1.9 mm (≤ 3 vertices) at f560–562 and f608–648, which reads as pressing.
  - mould vs beak: 3–9 vertices (one frame 19) during and after the smoothing (f584–763), 0.5–2 mm, on the mould's back rim where the beak meets the face.
  - fish strip: 1–3 vertices inside the beak walls while biting (f1517–1602), hidden by the beak's sides (same class v102 accepted).
- `limb_check.py`: only VetB's masked-out right arm inside its own masked-out torso (never rendered). `clip_scan.py`: only hits from the
  vets' masked-out other hand (never rendered); the visible gloves stay ≥ 34 mm from the eagle's body on the flagged frames.
- **Sky** measured on the final render: top (44–48, 211, 217) = #2CD3D9 → pale aqua toward the horizon (#B8D8E0), distant land fades into it (mist pass).
- Motion blur in the farm file uses shutter position **Start**, so no cut frame ever blends the previous shot's camera.

## Known limits
- In S9's high wide the water reads as a fairly dark green from above (ripples and reflections are subtle at that angle).
- S2's low front close-up shows the eagle's face head-on, a less familiar view of a bald eagle.
- The vets' gloved arms carry scrub sleeves to the frame edge; their bodies are never shown in the macros.

## Rebuild
```
EAGLE103=<eagle103.blend from scripts/prep_eagle103.py> PH_DIR=<folder of Poly Haven 1k blends> VO_MP3=EagleBeak_v103_VO.mp3 \
  blender -b EagleBeak_v101_60fps.blend --python scripts/build_v103.py -- EagleBeak_v103_60fps.blend
```
Poly Haven assets: `blender/pipeline/fetch_polyhaven.py <dir> 1k island_tree_02 dead_tree_trunk_02 boulder_01 namaqualand_boulder_02
rock_moss_set_01 namaqualand_stones_01 shrub_01 grass_bermuda_01 leafy_grass river_small_rocks brown_mud_rocks_01 meadow_2`.
The delivered file is that build plus the look-fix passes that are now functions in the scripts (`whiten_under_plumage`,
`recolour_stray_cards`, `plumage_opaque`, `plumage_no_shadow`, `river_water_detail`, `trout_skin`, `glue_subtle`); a fresh build runs them
directly. Budget about 60 min for a build on 4 CPU cores.
