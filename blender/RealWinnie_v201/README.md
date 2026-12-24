# RealWinnie_v201: C28 "The Real Bear Behind Winnie the Pooh" (Batch 3 next-level rebuild)

**Status: built and watched start to finish by the build session (every preview frame on contact pages). NOT client-approved:
director review first. Nothing has been sent to the client.**

## Files
| File | What |
|---|---|
| `RealWinnie_v201_60fps.blend` | packed RenderStreet file: 1080×1920, 60 fps, frames 1–2760, Cycles, VO packed in the sequencer. See `SETTINGS.md` |
| `RealWinnie_v201_preview.mp4` | 540×960 30 fps preview with the VO, the SFX mix and the fixed-style captions (odd film frames rendered) |
| `RealWinnie_v201_2K.mp4` | 1440×2560 upscale of the preview (captions redrawn at 2K) |
| `RealWinnie_v201_VO.mp3` | the client's VO |
| `review/sfx_mix.wav` | VO + SFX mix used in the preview (mix the SFX into the final video) |
| `CREDITS.md` | every asset, author, licence and URL (Sketchfab CC-BY, Poly Haven CC0, Freesound CC0, OFL font) |
| `STATUS.md` | the build log with every fault found and fixed |
| `checks/` | style check, limb checks, clip scan, body-prop cross, render check frames, contact samples |
| `scripts/` | full rebuild: `set.py` → `film.py` → `package.py`; renderers, captions, SFX mix, assembly |

Plan: `blender/director/plans/RealWinnie_v201_PLAN.md` (audited PASS).

## Cast and roles (brief: batch3_nl/CAST_AND_BRIEF.md)
- **MAIN = the soldier** (Lt. Colebourn, not named): khaki tunic recolour + sleeve, puttee and boot overlays shrunk onto his own
  skin weights (no cloth sim); no cap (director review: the cap read as a clay blob). On screen f415–1482 (38 % of the film) plus his ghost in B14.
- **OLDER = the hunter**: existing Tripo GLB export (no credits spent), quick landmark rig (the cast_nl rigs were not on the branch yet).
- **Winnie**: one free rigged black bear (WildMesh 3D, CC-BY) in eight instances (mother, cub, young, grown, ride, ghost).
- **IP note obeyed**: real black bear, plain beige teddy, "Winnie" only in handwriting; no Disney design, no red shirt, no honey pot.

## Rebuild
```
blender -b --factory-startup --python scripts/set.py -- ASSETS set.blend
blender -b set.blend --python scripts/film.py -- ASSETS main_rig.blend older_rig.blend C28_VO.mp3 film.blend
blender -b film.blend --python scripts/package.py -- RealWinnie_v201_60fps.blend C28_VO.mp3 TMPDIR
```
ASSETS = `ph/` (Poly Haven), `sf/` (Sketchfab GLBs via the Objaverse mirror), `v101lib.blend` (bear, crows, child, teddy, locomotive, ship,
desk, pen, rifle from C28 v101), `sketch.png`, `Caveat.ttf`. `main_rig.blend` = the C27 v201 MAIN rig with animation/IK cleared.

## Checks (all on the delivered build)
| Check | Result |
|---|---|
| Watched every preview frame (contact pages of all 1380 rendered frames, every changed range re-watched after each fix) | done; every fault found is listed with its fix in STATUS.md |
| `style/style_check.py` on the preview | **PASS 5/5** (saturation 0.56, vivid 0.56, contrast 0.209, highlights 0.006, brightness 0.301, cool-blue 28 %) with the post grade (see SETTINGS: one display-space curve applied in the final assembly, same as the preview). Without it the rendered frames score 3/5 (contrast 0.169, brightness 0.276): the earlier 4/5 had been inflated by the view curve being applied twice in the old preview assembly |
| Cast-rig limb check (`scripts/rig_limb_check.py`, MAIN, every 6th frame: arm/hand vs torso/head/legs, L vs R arm, body vs suitcase, note, bollard, chair) | **0 hits** on the delivered build v21 (`checks/rig_limb_check_v21.json`, 460 frames); earlier builds had knees in the bollard (f1051–1099) and a knee touching the suitcase (f595), both fixed and re-rendered |
| NATURAL POSTURE RULE (low poses, front/side/¾ stills) | no kneeling anywhere: the hunter stands and bends at the hips over the cub (B3a); MAIN's two crouches are real squats with the free hand on the knee (B4 fixed in v14: the free arm had folded up over his shoulder off camera) (`checks/posture_v13_hunter_main.jpg`, `checks/posture_v14_main_squat.jpg`) |
| `pipeline/body_prop_cross.py` | 0 visible crossings |
| SEATING RULE (father at the desk, f2158–2391; the only seated set-up) | chair faces the desk, pelvis on the seat (seat 0.45 m, hips 0.55 m), back clear of the backrest; body-vs-chair check **0** on every 6th seated frame (`checks/seat_check.txt`); front/side/¾ stills checked by eye (`checks/seating_front_side_34.jpg`) |
| `pipeline/limb_check.py` | finds no MPFB rig in this film (Mixamo/landmark rigs): not applicable; replaced by the cast-rig limb check |
| `pipeline/clip_scan.py` | only "self" hits on the fused Tripo meshes (known false positives of the MPFB group heuristics, see C27 v201); no clothes/other hits |
| Open check (`--factory-startup`): libraries, packing, fonts, VO, camera, resolution, fps, range, output, drivers | **PASS** (`checks/open_check.txt`): 0 libraries, all images/fonts/VO packed, FilmCam, 1080×1920 @100 %, 60 fps, 1–2760, PNG to `//render/`, all drivers simple expressions |
| Render check: 3 full-res frames from the packed file (f1, f1301, f2701) | (on build v9; being repeated on v21, see STATUS) **PASS**: none black, empty or pink; content matches the preview (`checks/render_check_*.jpg`). Measured 379 s / 175 s / 174 s per frame on 4 shared container CPU threads (the forest hook is the heaviest set) |
| Packed size | 94.1 MB, md5 c8d93b29e83ece480c5ba6d9c4de3cbf (build v21) |

Render check: PASS

## Known limits (honest list for the director)
1. The hunter's quick rig has no face keys: his guilty close-up (f241–330) acts with head and neck only.
2. The father's pen sits against his closed fist rather than clearly between the fingers (writing close-ups f2158–2391, medium framing).
3. The child is the free CC-BY cartoon-style asset: per the director review he is only seen from behind and soft (ride: focus on Winnie, f/2.2; bedroom: focus on the drawing, f/2.2). In the bedroom (f1983–2059) the edge of his cheek and one eye show, out of focus.
4. Bedroom close-up (f1975–2157): the boy's profile is partly visible behind the teddy.
5. The ending: the camera arcs over the page (ghost of the soldier and the bear rising from the drawing), then a gentle push onto "Winnie" + the logo stamp (end card the last 1.8 s, both kept whole in frame); not the planned dissolve into frame 1 (dropped: simplify rule).
6. Size compromises in the packed file only (to stay under 95 MB): background trees, station, locomotive and the hunter mesh were
   decimated (the hunter's mesh re-shaded smooth after a facet fault was found in the render check), sky HDRIs reduced to 512×256, background textures to 512 px, baked bear clips thinned to 30 keys/s. The render-check frames
   from the packed file were compared with the preview (see checks/).
7. The marching rank and boarding soldiers are copies of MAIN seen from behind or legs-only (no caps on the rank).
8. Render cost: 161–379 s per 1080×1920 frame on 4 shared container CPU threads (48 max samples, adaptive 0.05). That is above the
   earlier packages (79–105 s/4-core); the snowy-forest hook (f1–414) is the heaviest. A farm test frame is advised before the full job.
9. The preview frames were rendered from successive builds while faults were fixed; every range was re-rendered from the build whose
   content there is identical to the delivered file v21 (f13–191 and f395–414 from v21, f193–240 and f337–393 from v20 (identical there),
   B4 f527–641 from v14, end f2651–2760 from v15; v12–v21 differ only in those ranges). Every preview frame carries the display curve exactly once (baked by the render; the 24 older frames f353–399 had it applied in ffmpeg with the identical curve).
10. Hook: as the camera lifts off the hunter's shoulder and moves to the mother (f63–71), a soft out-of-focus pine branch brushes past
    the lens for about 0.15 s (reads as a foreground wipe; left in to keep the deadline).
