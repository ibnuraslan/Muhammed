# RealWinnie_v201: C28 "The Real Bear Behind Winnie the Pooh" (Batch 3 next-level rebuild)

**Status: built and watched start to finish by the build session (every preview frame on contact pages). NOT client-approved:
director review first. Nothing has been sent to the client.**

## Files
| File | What |
|---|---|
| `RealWinnie_v201_60fps_v5.blend` | packed RenderStreet file: 1080×1920, 60 fps, frames 1–2760, Cycles, VO packed in the sequencer. See `SETTINGS.md` |
| `RealWinnie_v201_preview_v5.mp4` | 540×960 30 fps preview with the VO, the SFX mix and the fixed-style captions (odd film frames rendered) |
| `RealWinnie_v201_2K_v5.mp4` | 1440×2560 upscale of the preview (captions redrawn at 2K) |
| `RealWinnie_v201_VO.mp3` | the client's VO |
| `review/sfx_mix.wav` | VO + SFX mix used in the preview (mix the SFX into the final video) |
| `CREDITS.md` | every asset, author, licence and URL (Sketchfab CC-BY, Poly Haven CC0, Freesound CC0, OFL font) |
| `STATUS.md` | the build log with every fault found and fixed |
| `checks/` | style check, limb checks, clip scan, body-prop cross, render check frames, contact samples |
| `scripts/` | full rebuild: `set.py` → `film.py` → `package.py`; renderers, captions, SFX mix, assembly |

Plan: `blender/director/plans/RealWinnie_v201_PLAN.md` (audited PASS).

## _v5 (Dec 28, client rule + client changes + director full audit; film build v40, package v41)
- **No logo, no end card, anywhere** (client rule Dec 28): the DA KRAS crate stencil on the dock and the stamp on the drawing are gone.
  The film ends on Christopher hugging his teddy, camera pushing in. The CC-BY credit is ONE small line (white 55 %, soft shadow,
  ~60 px from the bottom) over the last 2 s (44.0–46.0 s) only.
- Highlights: neon outline on the cub (~0:03) and the boy (~0:29) on their lines, 0.3 s fades; no rings.
- Scene order: hunter + cub hold the platform until the VO says "to a soldier"; MAIN first appears at f601.
- Ride: thighs rest on the fur (deepest point 5 mm into the fur surface, not visible), face lit by a key light that rides with him,
  orbiting/pushing camera, pats and laughs.
- Hug: both arms round the teddy (one hand under its belly, one at its side), teddy whole and fixed to his chest; squeeze and look-up
  in the bedroom and in the final shot (`checks/hug_variants_v5.jpg`, variant w5 chosen in the shot cameras).
- Dock: the two "white dots" by MAIN's head (lamp globes) removed. Hook: muzzle flash at the barrel tip (f9–12), smoke, recoil.
- "$20" readout stands upright facing the camera (lying flat it read as white junk on the platform floor).
- **Packaging fault found and fixed (affects every earlier package, _v2–_v4):** the glTF textures are all named `Image_0`,
  `Image_0.001`, … with no file path; package.py merged them as duplicates and wrote them to the same temp files, so props wore other
  props' textures in the packed file (the station building rendered as grey/blue patches, the crate as grey metal). Now deduped by
  content with unique temp names; package renders match the preview (`checks/render_check_v5_pkg_vs_preview_*.jpg`, before:
  `checks/render_check_v5_BEFORE_texture_fix.jpg`). **Do not render the old _v2–_v4 files.**

## _v4 (Dec 24, director review of v3)
- The father is seen: an OLDER cast-rig copy seated correctly at the desk (pelvis on the seat, seat check 0), face visible, real
  hands reaching the page by IK, the pen in his right hand; the camera moves on his face, with one 0.8 s pen insert on "stories".
  The desk was 1.0 m high (never noticed while the father was hands-only) and is now 0.78 m. Stills: `checks/father_seated_v4.jpg`.
- The bedroom move now ends on Christopher (no empty room corner).
- PACKAGING FIX: package.py decimated the OLDER mesh in a way that dropped its skin weights, so in the packed files (including _v2
  and _v3) the hunter/father stood in rest pose. Rigged meshes now keep their weights (23/23 groups); verified by full-res renders.

## _v3 (Dec 24, director review of _v2)
- Christopher is the studio's real 3D kid (CHILD_OVERALLS, rigged here, 1.12 m); the cartoon CC-BY boy is removed from the file.
  His face is shown on the ride ("named Christopher", front three-quarter) and through the bedroom and the ending.
- Bedroom re-shot: wide on him, his teddy and his bear drawing → push in to his face looking at it → the hug → move to the drawing
  (no static drawing-only stretch). Ending: push in to his face as he hugs his teddy, then the 1.8 s end card.
- Platform: the slow pans that showed empty ground and the railing are quick whips (one transitional frame each).
- Pose stills of the ride and the hug: `checks/kid_poses_v3.jpg`; kid vs bear: 0 vertices >2 cm inside.

## _v2 (Dec 24, director rules + director review of the 02:43 preview)
- No coloured/glowing outlines anywhere (all seven D2 compositor outlines removed; only the two plan rings on "cub" and
  "Christopher" remain); a hue scan of every preview frame finds no lime outline pixel outside the rings.
- Aqua, cloud-free sky on every exterior (camera-only gradient; the lighting still comes from the set HDRIs).
- No near-empty frames: no fog veils (straight cuts); the dock opens on the DA KRAS crate (logo now flat on the crate face) with
  MAIN, Winnie and the boarding soldiers; the crane ends on the soldiers on the gangway (no sky-only frame).
- No translucent ghost: B14 goes straight to the drawing; the film ends on Christopher (soft, focus on his bear drawing) hugging his
  teddy in front of the drawing, then the 1.8 s end card (the credit line appears only there).
- Audio: peak −6.5 dBFS, SFX ≥6 dB under the VO peak, ambience beds low (no constant hiss).
- Hook rule: the first 2 s are a moving 3D shot with characters on screen (push-in on the hunter at the shot, over his shoulder
  onto the bear and her cub).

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
| `style/style_check.py` on the preview | **PASS 5/5** (_v5: saturation 0.51, vivid 0.49, contrast 0.269, highlights 0.006, brightness 0.367, cool-blue 48 %) with the post grade (see SETTINGS) |
| Cast-rig limb check (`scripts/rig_limb_check.py`, MAIN, every 6th frame: arm/hand vs torso/head/legs, L vs R arm, body vs suitcase, note, bollard, chair) | **0 hits** on the delivered _v5 build (`checks/rig_limb_check_v40.json`, every 10th frame); _v4: 0 hits on 460 frames; earlier builds had knees in the bollard (f1051–1099) and a knee touching the suitcase (f595), both fixed and re-rendered |
| NATURAL POSTURE RULE (low poses, front/side/¾ stills) | no kneeling anywhere: the hunter stands and bends at the hips over the cub (B3a); MAIN's two crouches are real squats with the free hand on the knee (B4 fixed in v14: the free arm had folded up over his shoulder off camera) (`checks/posture_v13_hunter_main.jpg`, `checks/posture_v14_main_squat.jpg`) |
| `pipeline/body_prop_cross.py` | 0 visible crossings |
| SEATING RULE (father at the desk, f2158–2391; the only seated set-up) | chair faces the desk, pelvis on the seat (seat 0.45 m, hips 0.55 m), back clear of the backrest; body-vs-chair check **0** on every 6th seated frame (`checks/seat_check.txt`); front/side/¾ stills checked by eye (`checks/seating_front_side_34.jpg`) |
| `pipeline/limb_check.py` | finds no MPFB rig in this film (Mixamo/landmark rigs): not applicable; replaced by the cast-rig limb check |
| `pipeline/clip_scan.py` | only "self" hits on the fused Tripo meshes (known false positives of the MPFB group heuristics, see C27 v201); no clothes/other hits |
| Open check (`--factory-startup`): libraries, packing, fonts, VO, camera, resolution, fps, range, output, drivers | **PASS** (`checks/open_check.txt`): 0 libraries, all images/fonts/VO packed, FilmCam, 1080×1920 @100 %, 60 fps, 1–2760, PNG to `//render/`, all drivers simple expressions |
| Render check: frames rendered from the packed _v5 file (station f579, dock f1001, zoo f1301/f1461, father f2221, snow f101, ride f1641, end f2751) vs the preview | **PASS**: content matches the preview (`checks/render_check_v5_pkg_vs_preview_a.jpg`, `_b.jpg`). This check found the texture-swap packaging fault (see _v5). Earlier it found This check found that earlier packages had lost the OLDER cast's skin weights in decimation (he rendered in rest pose); fixed in package.py. ~200–230 s per frame on 4 shared CPU threads |
| Packed size | 92.0 MB, md5 e42a80ff223fdd7170431bc2d6d3b2cd (film build v40, package v41, _v5) |

Render check: PASS

## Known limits (honest list for the director)
1. The hunter's quick rig has no face keys: his guilty close-up (f241–330) acts with head and neck only.
2. (_v4) The father (OLDER rig) has no face animation; his writing hand holds the pen in a fist-like grip (the rig has no finger bones).
3. (_v3) Christopher holds two poses (seated astride, standing hug) with small spine/head changes; no lip or face animation (the kid rig has no face keys).
5. (_v5) The ending: Christopher hugging his teddy, squeezing it, then looking up, camera pushing in to the last frame; no end card. The ride pose splays his legs almost sideways: the bear is wide and his legs are short, and it is the only pose that does not sink into the bear.
6. Size compromises in the packed file only (to stay under 95 MB): background trees, station, locomotive and the hunter mesh were
   decimated (the hunter's mesh re-shaded smooth after a facet fault was found in the render check), sky HDRIs reduced to 512×256, background textures to 512 px, baked bear clips thinned to 30 keys/s. The render-check frames
   from the packed file were compared with the preview (see checks/).
7. The marching rank and boarding soldiers are copies of MAIN seen from behind or legs-only (no caps on the rank).
8. Render cost: 161–379 s per 1080×1920 frame on 4 shared container CPU threads (48 max samples, adaptive 0.05). That is above the
   earlier packages (79–105 s/4-core); the snowy-forest hook (f1–414) is the heaviest. A farm test frame is advised before the full job.
9. (_v2) The preview frames were rendered from successive builds while faults were fixed; every range was re-rendered from the build whose
   content there is identical to the delivered file v25: f1–1867, the outline ranges and f2365–2649 were re-rendered from v23–v25 (identical
   outside the dock f895–1149, which is from v25); the rest (interiors without sky) are unchanged frames from v12–v21. Every preview frame carries the display curve exactly once (baked by the render; the 24 older frames f353–399 had it applied in ffmpeg with the identical curve).
10. Hook: as the camera lifts off the hunter's shoulder and moves to the mother (f63–71), a soft out-of-focus pine branch brushes past
    the lens for about 0.15 s (reads as a foreground wipe; left in to keep the deadline).
