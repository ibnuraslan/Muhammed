# MosquitoPrinter_v204: C26 "They Built A 3D Printer Using Part Of A Mosquito"

**Status: v204 = director review fix on v204 (MAIN's mouth in the close-ups). Only the affected frames were re-rendered; the whole
38.5 s preview was watched start to finish (all 1155 frames, with captions) and the mouth shots were checked at full resolution
(1080×1920). NOT client-approved. Director review first.** v201–v204 are kept untouched.

## v204 changes (director review of v204, Dec 24)
1. **0:34.25–34.75 (13b close-up, f2076–2099), "the nozzle":** the teeth and lower lip jutted out below the moustache. Cause: MAIN's
   add-on mouth meshes (upper/lower teeth, tongue, dark mouth bag) sit in front of the lips in this profile view, and the shot used
   the open-mouth "wonder" face. Fix: a closed-mouth "wonder" face (brows up, eyes wide, no jaw/O shape), and the teeth, tongue and
   mouth bag are hidden for this shot only. The lips now meet cleanly under the moustache (checked at 1080×1920 on f2077/2089/2099).
2. **Same fault found and fixed at 0:04.85 (3b close-up opening, f291–299):** the first frames of that profile close-up showed the
   lower teeth under the moustache; the teeth/tongue/mouth bag are hidden there too (checked at 1080×1920 on f291/297/301).
   Every other shot (the grins etc.) keeps the teeth. Audio, captions, end card: unchanged from v204.
Nothing has been sent to the client.

## Files
- `MosquitoPrinter_v204_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2310). See `SETTINGS.md`.
- `MosquitoPrinter_v204_preview.mp4`: 540×960 30 fps preview with VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `MosquitoPrinter_v204_2K.mp4`: 1440×2560 upscale of the preview (≤95 MB).
- `MosquitoPrinter_v204_VO.mp3`: the client's VO padded with silence to 38.5 s. `CREDITS.md`: assets and SFX. `STATUS.md`: build log.
- `checks/`: limb checks (MAIN + WOMAN), style check, grade numbers, contact sample.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (+ `perf.py`, `woman.py`, `props_anim.py`, `devices.py`,
  `camera.py`), `captions.py`, `mix_sfx.py`, `queue_render.py` / `range_render.py` / `testframes.py`, `assemble_preview.sh`, `package.py`,
  `rig_limb_check.py`, `rig_extract.py` (MAIN rig from the C27 package). Plan: `blender/director/plans/MosquitoPrinter_v201_PLAN.md`.

## Cast
- **MAIN** (lead scientist): Tripo 01a29ec3 rig from FortyFruitTree_v201 with the HighwayHouse_v201 hair/skin fix; blue nitrile-glove
  recolour on the hands (vertex mask from the hand bone weights). On screen in 1b, 3a–c, 5c, 8b, 11b, 13b–c (~25%).
- **WOMAN** (colleague): `claude/cast-nl-rigs` Woman_rig.blend, in 3b–c, 5c, 8b, 11b, 13c.

## Rebuild
```
blender -b --factory-startup --python scripts/set.py -- ASSETS_DIR set.blend
WOMAN_RIG=Woman_rig.blend blender -b set.blend --python scripts/film.py -- main_rig.blend film.blend
blender -b film.blend --python scripts/package.py -- MosquitoPrinter_v204_60fps.blend MosquitoPrinter_v204_VO.mp3 TMPDIR
```
ASSETS_DIR holds the downloaded free assets (Sketchfab CC-BY via Objaverse, Poly Haven CC0; see CREDITS.md).

## Checks (on the delivered preview / packed file)
| Check | Result |
|---|---|
| Watched every frame: all 1155 frames of the final v204 preview MP4 (8 pages, with captions) + per-range pages of the re-rendered shots + full-resolution mouth crops | done; every fault found was fixed and re-rendered (STATUS.md lists them) |
| style_check.py (on MosquitoPrinter_v204_preview.mp4) | **PASS 4/5** (saturation 0.49, vivid 0.47, highlights 0.012, brightness 0.48, teal 77%; contrast 0.159 vs 0.185, v202: 0.177) |
| NL-K grade (all 1095 frames) | luma 121.5 (90–120), p2 18.5 (8–25), p98 199 (195–220), SD 47.6 (≥48), colourfulness 62.6 (38–70), S 0.50 (0.30–0.48), V 0.57 |
| Cast-rig limb check, every 2nd frame (arm vs torso, arm vs arm, hands vs printer/bed/slide/monitor; WOMAN also vs MAIN) | **0 hits** for MAIN and WOMAN (v201/v202 final file, checks/limb_*_v201final.json); v203 re-check of the changed lab shot f2076–2190, every frame: **0 hits** both (checks/limb_*_v203_13c.json) |
| clip_scan / limb_check / body_prop_cross (pipeline) | not applicable: they look for MPFB bone names; replaced by the cast-rig check above (as in C27/C32) |
| Packed file vs preview (factory-startup render of 4 frames) | match (v204 frames 291, 2085, 2151: mean abs diff 1.9 / 4.0 / 4.1 levels) |
| Natural posture rule (Dec 24) | no kneeling or squatting; the only low pose is bending at the hips over the microscope/printer |
| Seating rule (commit 23e87173) | not applicable: nobody sits in this film (MAIN and WOMAN stand in every human shot; the two lab stools are untouched props) |

## Known limits (honest list for the director)
1. Faces: the 22-key Tripo face kit; expressions change on every beat, but the faces stay slightly toy-like next to the sets.
2. Contrast is just under the style-check reference (0.177 vs 0.185); saturation slightly above the NL-K band. Both are grade-only
   (view transform / compositor) and can be tuned without touching the staging.
3. WOMAN is in 3b, 3c, 5c, 8b and 13c. She was taken out of the 11b face shot (her hair merged with MAIN's chin behind him).
4. The tweezers in S2 enter from the top of the microscope view with no hand (standard microscope view; the plan's fingertip option was dropped).
5. The procedural micro-printer, chitin tube, sand grain and lattice are stylised (no third-party asset for them).
