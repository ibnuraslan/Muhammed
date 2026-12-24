# MosquitoPrinter_v202: C26 "They Built A 3D Printer Using Part Of A Mosquito"

**Status: v202 = director review fixes on v201 (audio, two near-empty stretches, static ending). The changed ranges were re-rendered and
watched; the rest of the frames are v201's watched frames. NOT client-approved. Director review first.** v201 is kept untouched.

## v202 changes (director review of v201, Dec 24)
1. **Audio:** SFX 6 dB lower relative to the VO; the VO is at its delivered level (no normalisation). v201 had also dropped the mono VO
   3 dB in the stereo upmix and then normalised the whole mix to −1 dBFS; v202 keeps the VO 1:1. Mix peak −3.7 dBFS (v201: −1.0),
   mean −22.4 dB (VO alone: −22.5). The packed .blend's sound strip is the v202 mix.
2. **0:02.25 (S2b lift, f111–155):** the camera looks down onto the tweezer tips with the bright slide behind them (was black stage).
3. **0:15.75–16.25 (7a, f951–1010):** the camera tracks the needle tip down so the needle fills the frame until the tube top enters (was plain teal).
4. **0:35–36.25 (13c ending, f2100–2190):** slow push-in on MAIN, WOMAN and the printer (was a near-static pull-back); both stay in frame.
Nothing has been sent to the client.

## Files
- `MosquitoPrinter_v202_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2190). See `SETTINGS.md`.
- `MosquitoPrinter_v202_preview.mp4`: 540×960 30 fps preview with VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `MosquitoPrinter_v202_2K.mp4`: 1440×2560 upscale of the preview (≤95 MB).
- `MosquitoPrinter_v202_VO.mp3`: the client's VO padded with silence to 36.5 s. `CREDITS.md`: assets and SFX. `STATUS.md`: build log.
- `checks/`: limb checks (MAIN + WOMAN), style check, grade numbers, contact sample.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (+ `perf.py`, `woman.py`, `props_anim.py`, `devices.py`,
  `camera.py`), `captions.py`, `mix_sfx.py`, `queue_render.py` / `range_render.py` / `testframes.py`, `assemble_preview.sh`, `package.py`,
  `rig_limb_check.py`, `rig_extract.py` (MAIN rig from the C27 package). Plan: `blender/director/plans/MosquitoPrinter_v202_PLAN.md`.

## Cast
- **MAIN** (lead scientist): Tripo 01a29ec3 rig from FortyFruitTree_v201 with the HighwayHouse_v201 hair/skin fix; blue nitrile-glove
  recolour on the hands (vertex mask from the hand bone weights). On screen in 1b, 3a–c, 5c, 8b, 11b, 13b–c (~25%).
- **WOMAN** (colleague): `claude/cast-nl-rigs` Woman_rig.blend, in 3b–c, 5c, 8b, 11b, 13c.

## Rebuild
```
blender -b --factory-startup --python scripts/set.py -- ASSETS_DIR set.blend
WOMAN_RIG=Woman_rig.blend blender -b set.blend --python scripts/film.py -- main_rig.blend film.blend
blender -b film.blend --python scripts/package.py -- MosquitoPrinter_v202_60fps.blend MosquitoPrinter_v202_VO.mp3 TMPDIR
```
ASSETS_DIR holds the downloaded free assets (Sketchfab CC-BY via Objaverse, Poly Haven CC0; see CREDITS.md).

## Checks (on the delivered preview / packed file)
| Check | Result |
|---|---|
| Watched every frame (11 contact pages of all 1095 preview frames, with captions) + per-range pages during the build | done; every fault found was fixed and re-rendered (STATUS.md lists them) |
| style_check.py (on MosquitoPrinter_v202_preview.mp4) | **PASS 4/5** (saturation 0.51, vivid 0.53, highlights 0.007, brightness 0.47, teal 84%; contrast 0.177 vs 0.185) |
| NL-K grade (all 1095 frames) | luma 121.5 (90–120), p2 18.5 (8–25), p98 199 (195–220), SD 47.6 (≥48), colourfulness 62.6 (38–70), S 0.50 (0.30–0.48), V 0.57 |
| Cast-rig limb check, every 2nd frame (arm vs torso, arm vs arm, hands vs printer/bed/slide/monitor; WOMAN also vs MAIN) | **0 hits** for MAIN and for WOMAN on the packed final file (checks/limb_main_final.json, checks/limb_woman_final.json) |
| clip_scan / limb_check / body_prop_cross (pipeline) | not applicable: they look for MPFB bone names; replaced by the cast-rig check above (as in C27/C32) |
| Packed file vs preview (factory-startup render of 4 frames) | match (mean abs diff 0.2–4.7 levels; noise + 1K prop textures) |
| Natural posture rule (Dec 24) | no kneeling or squatting; the only low pose is bending at the hips over the microscope/printer |
| Seating rule (commit 23e87173) | not applicable: nobody sits in this film (MAIN and WOMAN stand in every human shot; the two lab stools are untouched props) |

## Known limits (honest list for the director)
1. Faces: the 22-key Tripo face kit; expressions change on every beat, but the faces stay slightly toy-like next to the sets.
2. Contrast is just under the style-check reference (0.177 vs 0.185); saturation slightly above the NL-K band. Both are grade-only
   (view transform / compositor) and can be tuned without touching the staging.
3. WOMAN is in 3b, 3c, 5c, 8b and 13c. She was taken out of the 11b face shot (her hair merged with MAIN's chin behind him).
4. The tweezers in S2 enter from the top of the microscope view with no hand (standard microscope view; the plan's fingertip option was dropped).
5. The procedural micro-printer, chitin tube, sand grain and lattice are stylised (no third-party asset for them).
