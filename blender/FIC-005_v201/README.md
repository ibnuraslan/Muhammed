# FIC-005 "The Museum That Displays Things Before They Exist" (v201)

Vertical 1080×1920, 60 fps, Cycles, one camera (hard-cut joins), synced to the client VO. Director plan:
`blender/director/plans/FIC005_MuseumFuture_PLAN.md`.

## Files
- `FIC-005_v201_60fps.blend`: packed RenderStreet file (195.7 MB, **Git LFS**), frames **1–3138**. See SETTINGS.md.
- `FIC-005_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX and captions (the exact package, watched frame by frame).
- `FIC-005_v201_2K.mp4`: 1440×2560 upscale of the same preview (73 MB).
- `FIC-005_v201_VO.mp3`, `anchors_vo.json`, `words_vo.json`: VO and the sync record.
- `segments/`: lossless FFV1 preview segments (split render; range fixes were re-rendered from the final package and spliced in).
- `scripts/`: the whole build (`film.py` → f_setup, f_perf, f_cam, f_final), sets, props, UI textures, captions, SFX mix, package.
- CREDITS.md (Poly Haven CC0, Freesound CC0; no CC-BY credit line needed), STATUS.md (build log).

## Story and cast
MAIN (Leo, the museum employee, the lead, on screen ~70%; his staff tee is stitched "LEO", so the exhibit shirt and his own shirt
match); OLDER = the curator (planted at "Nobody knows", returns at the end); SECOND (recoloured green) + a MAIN copy = paramedics;
WOMAN = an animated visitor (opening, phone/newspaper/trophy reactions, "Nobody knows"); SECOND/MAIN copies = baked visitors. No logo, no end card: the hall banners read the fictional "MUSEUM OF TOMORROW"; one small CC0 credit line sits over the last 2 s of the preview/2K only.

## Checks
- Style gate `style_check.py` on the preview: **PASS 5/5**. Director rules: one highlight only (end label), no credit line, audio peak -6 dBFS with SFX under the VO, aqua cloudless sky.
- `rig_limb_check` (Leo, curator): Leo's two hit ranges fixed (plinth contact at the scoop, the cut tee under the blanket);
  curator 0 hits. SECOND check log is in the scratch run only (not re-run on build 7).
- Opens with `--factory-startup`: no warnings, no missing files, 0 libraries.
- Watched every frame of the final preview (contact pages of all 1569 frames) after all fixes.

## Known limits (honest)
- The fire/run section plays about 1.6× faster than built (the VO is fast there; retime ratio 0.59–0.68).
- The trophy plaque close-up (about f651–779) is a slow push for about 2.1 s.
- The curator is seen mostly from a high angle (cap brim) during the placement shot.
- The end label is a lit e-ink panel for about 2 s before EXHIBIT ACQUIRED (it flickers by itself as scripted).
- The .blend is over 95 MB (three HD cast rigs with face keys + 12 visitors), so it is in Git LFS.
- Full-resolution farm timing was not measured (no 1080×1920 test frame rendered in this session).
