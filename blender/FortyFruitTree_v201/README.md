# FortyFruitTree_v201: C27 "He Grew 40 Different Fruits On One Tree"

**Status: built, preview watched start to finish by the build session. NOT client-approved. Director review first.**
Nothing has been sent to the client.

## Files
- `FortyFruitTree_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2345). See `SETTINGS.md`.
- `FortyFruitTree_v201_preview.mp4`: 540×960 30 fps preview with VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `FortyFruitTree_v201_2K.mp4`: 1440×2560 upscale of that preview (85 MB).
- `FortyFruitTree_v201_VO.mp3`: the client's VO. `CREDITS.md`: assets (all CC0). `STATUS.md`: build log.
- `checks/`: rig sheets, grade numbers, style check, clip_scan, arm check, a preview contact sample.
- `scripts/`: everything that rebuilds the film (`b1_set.py` → `film.py` + `film_*.py`), the rig pipeline (`scripts/rig/`),
  preview/range renderers, captions, SFX mix, packaging. Plan: `blender/director/plans/FortyFruitTree_PLAN.md`.

## The Grafter (new main character)
Tripo 01a29ec3 (HD v3.5). Tripo auto-rig failed, so it was rigged in Blender with the cast-v2 pipeline plus a new part
labeller: Mixamo skeleton, IK arms, real eyes, lip slit, 22 face keys (blink, brows, visemes, composites), tee recoloured to
mustard #C9961E. Turnaround and pose sheets in `checks/` (no tears or melted joints).

## Checks (on the preview / packed file)
| Check | Result |
|---|---|
| Watched every frame (14 contact pages of all 1173 preview frames + per-range pages during the build) | done, faults fixed (see STATUS.md) |
| Arm vs torso / left vs right arm (cast-rig limb check, every 6th frame) | **0 hits** |
| clip_scan (pipeline, MPFB-era) | flags "self" hits in 8 ranges. On this rig its hand/finger vs head/neck/foot groups never come closer than 0.20 m (measured), so these are false positives of the MPFB group heuristics; listed in `checks/clip_scan.json` |
| limb_check.py / body_prop_cross.py (pipeline) | not run: both look for MPFB bone names (`upperarm01.L` …) and find no character on this Mixamo rig. Replaced by the cast-rig arm check above and by watching every hand frame |
| style_check.py | PASS (4/5) |
| NL-K grade (all 1173 frames, above the caption band) | luma mean 92 / median 86 (90–120), p2 4.6 (8–25), p98 195 (195–220), SD 55 (≥48), colourfulness 51 (38–70), HSV S 0.55 (0.30–0.48) |

## Known limits (honest list for the director)
1. Grade: median luma slightly under target, blacks a little crushed (p2 4.6), saturation a little high. Fixable in the
   compositor curve/exposure without re-staging.
2. The canopy carries 280 fruits in 40 procedural colour varieties, but at canopy distance they read mostly as reds and greens,
   not 40 clearly different fruits.
3. The Grafter's fingers come from a template (Tripo fused them): grips read in the macros but are not a tight anatomical fist.
4. Face skin is smooth/toy-like next to the photoreal orchard; the root cutaway and cross-section are stylised.
5. The last ~1.3 s (f2268–2345) is a slow rise over the canopy with him looking up, light action for an ending.
6. The palm-on-trunk loop from the plan was dropped (simplify rule); the hand-on-tape beat in S17 was also dropped.
