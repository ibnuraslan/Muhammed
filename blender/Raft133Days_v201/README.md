# Raft133Days_v201: C23 "He Survived 133 Days At Sea By Turning Everything Into Bait" (Batch 3 next-level rebuild)

**Status: built; the preview was watched start to finish (every frame, contact pages of the assembled MP4) by the build session.
NOT client-approved. Director review first. Nothing has been sent to the client.**

## Files
- `Raft133Days_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2330, everything packed incl. the VO strip). See `SETTINGS.md`.
- `Raft133Days_v201_preview.mp4`: 540×960 30 fps preview with the client VO, the SFX mix and the fixed-style captions + CC-BY credit line
  (every 2nd frame rendered from the exact packed file).
- `Raft133Days_v201_2K.mp4`: 1440×2560 upscale of that preview.
- `Raft133Days_v201_VO.mp3`: the client's VO (`briefs/batch3/vo/C23_VO.mp3`). `sfx/`: the SFX clips of the mix.
- `CREDITS.md` (11 CC-BY Sketchfab models, CC0 HDRI/texture, CC0 SFX), `SETTINGS.md`, `STATUS.md` (build log with measured times).
- `checks/`: limb check, grade numbers, style check.
- `scripts/`: everything that rebuilds the film:
  `extract_rig.py` (MAIN rig from the C27 package) + `hairfix.py` (C32 hair/moustache fix) → `set.py` (sea, sky, raft, props) →
  `film.py` (+ `film_props.py`, `film_shots.py`, `film_flash.py`, `film_end.py`, `film_devices.py`, `film_camera.py`; `hands.py` measured grips)
  → `package.py`; `queue_render.py` (preview frames), `captions.py`, `mix_sfx.py`, `assemble_preview.sh`, `rig_limb_check.py`, `grade_metrics.py`.
  Plan: `blender/director/plans/Raft133Days_v201_PLAN.md`.

## Rebuild
```
B=/opt/blender/blender-5.2.2-linux-x64/blender
$B -b --factory-startup --python scripts/extract_rig.py                       # needs the C27 package blend (path inside)
$B -b --factory-startup --python scripts/set.py -- V101.blend ASSETS set.blend  # V101 = the v101 package (CC-BY models), ASSETS = Poly Haven files
$B -b set.blend --python scripts/film.py -- main_rig.blend film.blend
$B -b film.blend --python scripts/package.py -- Raft133Days_v201_60fps.blend Raft133Days_v201_VO.mp3 TMP
```

## The film (one camera, 47 set-ups, timed to the VO)
MAIN is the castaway and the only person in the film (faded, salt-stained tee + stubble; clean tee in the flashback).
Spring drawn out of the torch → bent into a J hook (lime outline) → cast, the small fish bites → bait → a tuna strikes, hauled onto the planks →
knife, strips → hung on the drying line, dried in the sun → the smell, a gull lands on the post, both hands take it → bait again, a fin circles,
the shark strikes, is hauled up and slides onto the raft, snaps; he falls back → grabs the water container, two blows → eats a dark strip →
flashback (daylight, historical): clean tee at the ship's rail, the torpedo wake, the fireball on the hull, the ship goes down → alone on the raft,
cyan ring → the four things he has (torch, tin, rope, knife) → present: the catch chain on the line glows one by one → time-lapse, DAY 1 → 133 →
the fishing boat's bow (DA KRAS FILMS name board), a life ring on a rope; he grabs it with both fists and is drawn in, laughing.

## Checks (on the packed file / the preview)
| Check | Result |
|---|---|
| Watched every frame (12 contact pages of all 1165 preview frames, captions on) + per-batch sheets during the render | done; faults fixed and re-rendered (STATUS.md) |
| Cast-rig limb check (arm vs torso / other arm / legs, body vs props, every 6th frame) | **0 arm-in-body hits**. Remaining flags: life ring (torus false positive, checked in a side render), f2233 (one kneel→stand transition frame in a wide shot), f1273/1279 (4 vertices of a foot vs the shark's fin, off screen in a face close-up) |
| clip_scan / limb_check / body_prop_cross (pipeline, MPFB-era) | not applicable: they look for MPFB bone names and find no character on this Mixamo rig (same as C27); replaced by the cast-rig check above |
| style_check.py (on the preview MP4) | **PASS 5/5** (sat 0.55, vivid 0.51, contrast 0.23, highlights 0.4 %, brightness 0.42, cool sky 100 %) |
| NL-K grade (preview MP4, above the caption band, every 2nd frame) | luma median 123 (target 90–120; F5 fail >125), p2 17.8, p98 205, SD 50.5, clip 0 %, colourfulness 61, **HSV S 0.55 (target 0.30–0.48)**, V 0.58 |

## Known limits (honest list for the director)
1. Faces: the MAIN rig's 22 shape keys carry the acting; in some backlit close-ups (S28, S32) the face is darker than ideal.
2. The time-lapse (S42) and the top-down "alone" shot (S36) show MAIN small in a large sea for ~1 s each (intended scale, but light on detail).
3. The bait fish (S07) and the tuna rising (S11) are seen through the water: readable, darker than the rest.
4. Gull: rigid models (flying / perched / held) swapped on the landing and the grab; no wing animation.
5. Shark: rigid model with keyed thrash; no jaw animation (the "snap" is a body lunge + SFX).
6. Sky: the camera sees the tinted CC0 pure-sky HDRI (NL-S: no flat gradients); measured top ≈ #36A9B7, close to but not exactly the old #2CD3D9
   target (AgX cannot output that value).
7. Grade: median luma (123) and saturation (0.55) are a little above the NL-K targets (inside the fail lines). A compositor tweak
   (saturation 0.9, exposure −0.2) would fix it but was not applied, so the package stays identical to the watched preview.
8. Casting vs history: the real castaway (Poon Lim) was a young Chinese steward; MAIN is mandated and the VO names no one.
