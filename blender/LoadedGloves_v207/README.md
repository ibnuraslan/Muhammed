# LoadedGloves_v207: C33 "They Removed The Padding From His Boxing Gloves" (director final-review fixes of v206)

**Status: built; every re-rendered frame watched + 4 fps checklist pass. NOT client-approved. Director review first.**
Nothing has been sent to the client. v201-v206 are kept untouched.

## What changed from v206 (director final review: FAIL, 3 points)
1. 37.75-45 s: glove inserts are 1 s or less, cut with faces (trainer twice with his face visible, SECOND, MAIN); the
   cross-section glove stands on the officials' table in the arena (lamp, fans behind), not on the aqua backdrop.
2. Ending: a clear push-in (2.15 m to 1.3 m) rising to MAIN's face; MAIN looks down at his son, then lifts his head, jaw tight.
3. 1-2 s: neutral face fill on SECOND's fight close-up (no orange skin).
Re-rendered: f61-121, f2267-2374, f2447-2825 only.

## Files
- `LoadedGloves_v207_60fps.blend` (1080x1920, 60 fps, frames 1-2825; 94.1 MB; md5 93fdebe0e81f21da4efdd37d2c828b1d).
- `LoadedGloves_v207_preview.mp4` (540x960 30 fps, 47.1 s), `LoadedGloves_v207_2K.mp4` (1440x2560, 86.3 MB).
- Package vs preview (factory startup, 4 frames): RMSE 1.9-4.3 % (4.3 % = smoother glove leather from the resized textures).
- Audio peak -6.76 dB.

## What changed (director full audit, 10 points; client rules: no rings, story order, no end card)
1. MAIN's close-ups are medium close-ups at 50-65 mm (were 30-46 mm at 0.3-0.5 m).
2. No ropes across MAIN's face: the apron shots are from his side, outside or alongside the ropes.
3. "The glove was far thinner": MAIN at the officials' table squeezing the glove, a 1 s thin-vs-normal ghost insert, his reaction.
4. "Small holes": a 0.45 s macro, then MAIN's face reacting.
5. No BANNED ring: the hooked gloves' own outline glows neon while the VO names them (0.3 s fades).
6. Cross-section stretch: beats of 2 s or less, intercut with the trainer clasping his hands and dropping his head.
7. The trainer in the cell acts: hands clasp between his knees, head drops.
8. Ending: father and son in the corner, camera pushing in, the son lifts his head; no end card; one small CC-BY line
   (0.0078 x H, white 55 %, soft shadow, 60 px at 1920) over the last 2 s.
9. MAIN's hair: dark matte material in every shot.
10. Audio remixed (no glove-flight whoosh, squeeze/cut cues): peak -6.76 dB, 4 kHz highpass mean -45.3 dB.
Story order: each character's head projected into the camera on every 6th frame; nobody is shown before the VO names them.

## Files
- `LoadedGloves_v206_60fps.blend` (1080x1920, 60 fps, frames 1-2825; 94.1 MB; md5 3b512cf1c6680e0c2939ce1cb0faa18e).
- `LoadedGloves_v206_preview.mp4` (540x960 30 fps, 47.1 s), `LoadedGloves_v206_2K.mp4` (1440x2560, 85.5 MB).
- Package vs preview (factory startup, 6 frames): RMSE 1.2-3.8 % (the 3.8 % frame differs only by preview motion blur).
- `checks/v206_4fps_p1.jpg`, `checks/v206_4fps_p2.jpg`: the 4 fps checklist pass.

## Earlier changes (v204, kept)
## What changed from v204 (client rule Dec 28 + MASTER_CHECKLIST.md)
- The 2 s end card is gone: the film ends on its final shot (47.1 s). No logo card, white box or title anywhere.
- The CC-BY credit is ONE small line over the last 2 s (45.1-47.1 s): Carlito Bold (`blender/assets/fonts`, OFL), 0.0078 x H
  (15 px at 1920; 7.5 px in the 540 preview, 20 px in the 2K), white at 55 % opacity, soft shadow, 0.03125 x H (60 px at 1920)
  above the bottom edge (`scripts/credit_small.py`, `scripts/assemble_v3.sh`). The final shot (the glove flying at the lens,
  f2735-2825) is 1.5 s long, so the line starts 0.45 s before it, in the last cutaway shot.
- Re-composite only: no frame re-rendered. The packed .blend is the v204 file (it never contained an end card): md5 4f8353ab9861aa5461a6fafbff171b29.

## Files
- `LoadedGloves_v205_60fps.blend` (1080x1920, 60 fps, frames 1-2825; 94.1 MB; md5 4f8353ab9861aa5461a6fafbff171b29).
- `LoadedGloves_v205_preview.mp4` (540x960 30 fps, 47.1 s), `LoadedGloves_v205_2K.mp4` (1440x2560, 82.1 MB).
- Audio: peak -6.76 dB; 4 kHz highpass mean -45.2 dB (checklist: below about -40).
- `checks/v205_4fps_p1.jpg`, `checks/v205_4fps_p2.jpg` (the 4 fps checklist pass), `checks/v205_credit_line_2K.png`.

## Earlier changes (v204, kept)
## What changed from v203 (director review: FAIL, small, 2 points)
1. 0:35.0-35.75 cell wide shot ("the boxer and his trainer"): the camera was high and in front, so the boxer's horizontal thighs
   pointed at the lens and read as standing legs. Now a lower front-left 3/4 view (`camera.py`, S12 f2115-2159): both men read
   seated, hips on the mattress, thighs horizontal (seat contact measured in v201: 0 crossings, butt gap under 1 cm).
2. 0:31.5-33.5 MAIN's hair read grey under the top light: in his eye-level close-up (f1890-2004 only) the hair material is
   darker and less glossy (keyed, `film.py`), so it matches the dark brown of the rest of the film.
Re-rendered: f1889-2004 and f2115-2159 only (81 preview frames); everything else is the watched v203 preview.

## Files
- `LoadedGloves_v204_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2825; 94.1 MB; md5 4f8353ab9861aa5461a6fafbff171b29).
- `LoadedGloves_v204_preview.mp4` (540x960 30 fps, 49.1 s with the 2 s end card), `LoadedGloves_v204_2K.mp4` (1440x2560, 82.2 MB).
- Package vs preview (factory startup, 4 frames incl. both fixes): RMSE 0.9-2.6 %.

## Earlier changes (v203, kept)
## What changed from v202 (director review: FAIL, 2 points)
1. The son's curly hair (clay / brain-like blobs) -> real strand hair (`scripts/strandhair.py`): the dark hair region of his mesh
   is melted smooth (weighted Laplacian before the armature) and darkened matte, then covered with ~40k short, curly,
   back-combed strands (Geometry Nodes curves rebuilt every frame on the armature-deformed scalp, thin tubes, dark-brown
   anisotropic shader). The fringe stays above the brow so the bruise reads.
2. MAIN at 0:31.5-33.25 -> eye-level medium close-up (50 mm, from in front of him over his son's head; was a high-angle close-up),
   his head nearer level in that beat (eyes down to his son), so his face and the approved hair read normally.
Re-rendered: every frame with the son in it (f1-40, f181-346, f599-720, f1595-2114, plus f41-180 on the first v203 pass).
Render cost: the strand hair roughly doubles Cycles time on frames with the son (~45 s vs ~25 s per 540x960 frame, 6 spp, 2 threads).

## Files
- `LoadedGloves_v203_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2825; 94.1 MB; md5 ffe0af44e6a3dd3cb312b4b877467176).
- `LoadedGloves_v203_preview.mp4` (540x960 30 fps, 49.1 s with the 2 s end card), `LoadedGloves_v203_2K.mp4` (1440x2560, 82.9 MB).
- Package vs preview (factory startup, 5 frames incl. the hair close-ups): RMSE 0.9-2.7 %.

## Earlier changes (v202, kept)
## What changed from v201 (director review: FAIL, 6 points)
1. MAIN's near-kneel crouch (0:26.5-28, S10-S11) -> he stands at his son's right side, leaning in, left hand resting on the
   son's shoulder (`film.py`).
2. MAIN's face at 0:31.5-33.25 -> vision blur removed (in focus); POV now a 60 mm single aimed at his head from beside the son
   (was 32 mm at 0.2 m: wide-angle distortion); grief/sad/tender face presets softened (`devices.py`, `camera.py`, `chars.py`).
3. Crowd at 0:10-10.5 / 0:13-14.5 -> per-fan hue shift removed, every fan keeps the real cast colours (`crowd.py`).
4. Glowing outlines at 0:16-17 / 0:44.5-45.25 -> all compositor outlines removed everywhere, plus the glowing damage/bruise/hole
   highlight rings (`devices.py`). The BANNED stamp (not flagged) stays.
5. Credit line -> removed from the picture; a 2 s end card after the film (`endcard.py`, `assemble_v2.sh`; preview/2K = 49.1 s).
6. Audio peak -5.1 dB -> -6.76 dB (`limit_mix.sh`, alimiter 0.46 + 2 s pad).
7. HOOK rule (director message): the first 2 s are a moving push-in on the hook landing (~1.3 m -> 0.75 m from the son's
   face; before, the camera arced and drifted slightly back), then the SECOND close-up dollies in (`camera.py`).
Re-rendered: f1-2114 (crowd/pose changes reach every arena shot) and the outline frames in S12-S13; the rest reused from the
watched v201 preview.

## Files
- `LoadedGloves_v202_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2825; md5 829c84bb869f1608ac5b1f80592f3430).
  The end card is not in the .blend (preview/2K only; credit text in `CREDITS.md`).
- `LoadedGloves_v202_preview.mp4`: 540x960 30 fps, VO + SFX (limited) + captions + 2 s end card. `LoadedGloves_v202_2K.mp4`: 1440x2560 (crf 20).
- Package vs preview (factory startup, 7 frames): RMSE 1.1-1.8 %; the cutaway glove (S13, ~0:41-45.5) renders smoother
  leather in the package (resized textures + decimated glove mesh) than the fine dotted weave in the preview (4.5 %): same as v201.
- `scripts/`: as v201 plus `endcard.py`, `assemble_v2.sh`, `limit_mix.sh`, `seatcheck.py`.

## Cast (MAIN character rule)
| Key | Role | Screen time |
|---|---|---|
| MAIN | the injured boxer's father: watches at the apron, grows suspicious, points, rushes over, grabs the winner's glove, confronts it at the officials' table, stands by his son, hand on his shoulder | lead, on screen S03–S07, S09–S11 (~39 %) |
| YOUNG | the son (red gloves, bruise blooms on his left cheek/eye) | S01–S04, S10–S11 |
| SECOND | the winner who cheated (maroon hoodie, maroon "loaded" gloves = the hero prop) | S01–S07, S12–S13 |
| OLDER | SECOND's trainer (cheers in S05, in the cell in S12) | S05, S12 |
Costumes are the cast's own clothes + overlay boxing gloves (Child Of the hand bones), no cloth sim.

## Shots (frames = VO timing, 60 fps)
S01 1–180 hook: SECOND's glove on the son's cheek (slow motion), medium, SECOND's face, jab-jab-hook · S02 181–342 slow-mo hook +
red damage ring, bruise blooms · S03 343–526 father at the apron (logo on the skirt) · S04 527–784 suspicion push-in, over his
shoulder to the son, bruise macro + pink ring, he points · S05 785–947 the winner celebrates, the father runs along the ringside ·
S06 948–1056 he grabs the winner's glove (one real grip) · S07 1057–1145 the squeeze dents the glove, "it felt wrong" ·
S08 1146–1315 aqua stage: cyan ghost of a normal glove inflates round the thin one · S09 1316–1594 officials' table: lamp,
magnifier, three holes with red rings · S10 1595–1815 corner: son on the stool, father crouched · S11 1816–2114 eye macro,
blurred double POV of his father, gloves laid on the canvas · S12 2115–2374 cell: SECOND + trainer, BANNED stamp on the hung
gloves · S13 2375–2825 SECOND's head drops (admits), cutaway: padding slides out, plaster wrap hardens (lime outline), the glove
flies at the lens.

## Checks (on the delivered preview / film file)
| Check | Result |
|---|---|
| Watched every frame | yes: 15 contact pages of all 1413 frames of the assembled preview (with captions), plus per-batch reviews while rendering; every fault found was fixed and re-rendered (see STATUS.md) |
| Blank / black / flat frame scan | 0 |
| style_check.py | PASS 5/5 (`checks/style_check.txt`) |
| NL-K grade | luma 96 median (90–120), p2 14 (8–25), p98 215 (195–220), SD 55 (≥48), colourfulness 59 (38–70), S 0.50 (0.30–0.48, slightly high) |
| glove_check (gloves vs other bodies and gloves, f1–1145, every 3rd) | 0 punches into a head or a glove. Only the grab: 8–20 sampled glove verts up to ~2 cm into the father's fingertips (f973–1099), the fingers pressing a padded glove; checked by eye in full-res crops (clean wrap) |
| rig_limb_check MAIN (every 6th) | 0 hits on screen (hits only while he is parked off-set) |
| rig_limb_check YOUNG / SECOND / OLDER | 26–40 probe hits per frame = the Tripo clothing baseline (the unposed rest mesh scores 37–95, `checks/rest_*.json`); arms checked by eye |
| Full-res hand crops (1080×1920) | grab, squeeze, father's hands in S10: clean |
| Package re-render vs preview (8 frames at 540×960) | RMSE 1.2–3.2 % (sampling noise + texture recompression) |
| clip_scan / limb_check / body_prop_cross (pipeline) | not applicable: they select MPFB rigs; replaced by the cast-rig checks above (as C27) |

## Package notes
- 91.7 MB packed. To fit under 95 MB the package step (`scripts/package.py`) decimates: supporting-cast bodies to 47 % (weights kept),
  crowd meshes to 25 %, glove meshes (welded, 40 %; the two with shape keys untouched); textures: supporting cast 4K → 2K, crowd 1K,
  walls/floor/steps 1K, HDRI 1K, JPEG q86. MAIN keeps his full mesh and 4K textures. Verified against the preview (table above).

## Posture / seating rules
- NATURAL POSTURE (commit 2369d772): the only low pose is the father's crouch beside his son (S10–S11), a heels-up squat on his
  feet (no kneeling). Checked front/side/3-4; his right toes were 12 cm in the canvas and were fixed (both feet on the canvas).
- Seating (SEATING RULE): the son on the corner stool and SECOND/trainer on the cot sit on the seat surface. Measured on every seated
  frame (`scripts/seatcheck.py`, BVH body vs seat): 0 crossings at 5 mm vs stool, canvas, mattress, cot, blanket; butt gaps 0.2–0.8 cm,
  feet on the floor. Front/side/3-4 stills: `checks/ss_*.jpg`. Package md5 c966ac0ec98683c006949de21484f610.

## Known limits (honest list for the director)
1. Supporting cast (son, SECOND, trainer) have no face shape keys: their acting is head/posture/camera; the son's close-ups in
   S10–S11 hold ~3 s on a slow push-in.
2. The boxers wear their own clothes (varsity jacket / hoodie) with overlay gloves, per the cast rule (no cloth sim, no trunks).
3. The S08 ghost glove shows fine mesh lines (reads as a hologram); the officials appear only through their table and tag.
4. Grade saturation 0.50, a touch over the 0.48 target.
5. Crowd = our earlier cast (Adam, Benny, Frank, Cole), baked into four poses each; Mia's auto-rig failed and is not used.
