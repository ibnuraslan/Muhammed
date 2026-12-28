# HighwayHouse_v201: C32 "They Built A Highway Around His House" (from-scratch rebuild)

**Status: built, final preview watched start to finish by the build session (all 26 contact pages of the 1272 preview frames).
NOT client-approved — director review first. Nothing has been sent to the client.** Not entered as READY in FINAL_PACKAGES.md.

## Files
- `HighwayHouse_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2543, 96 MB, factory-startup safe). See `SETTINGS.md`.
- `HighwayHouse_v201_preview.mp4`: 540×960 30 fps preview (every 2nd film frame) with the client VO, 99 CC0 SFX cues,
  the fixed-style captions and the 5 s CC-BY credit line (end−10 s to end−5 s).
- `HighwayHouse_v201_2K.mp4`: 1440×2560 upscale of that preview (84 MB).
- **`HighwayHouse_v201_preview_nocard.mp4` / `HighwayHouse_v201_2K_nocard.mp4` (CURRENT, Dec 28):** the audiofix cut with
  the client's Dec 28 credit rule applied. There is no logo, end card or title; the film ends on the final driving shot. The CC-BY
  credit is ONE small line (Inter SemiBold, ≈0.008×H, white @ 55 %, soft shadow, 60 px above the bottom at 1920 scale)
  over the last 2 s only (40.38 s → end). Every frame outside the old and new credit windows is identical to the audiofix files.
- `HighwayHouse_v201_preview_audiofix.mp4` / `HighwayHouse_v201_2K_audiofix.mp4` (Dec 24, superseded): the same video
  streams (copied bit-for-bit, not re-encoded) with the client's audio fix: the repeated "Glitch Whoosh" swish (47 cues,
  heard as a scissors-like loop from start to end) is removed and every remaining SFX is 6 dB lower (SFX bus peak
  −8.6 → −14.6 dBFS). The VO is unchanged. The .blend now carries the matching SFX stem (packed, channel 2) under the VO strip.
- `HighwayHouse_v201_VO.mp3`: the client's VO. `CREDITS.md`: every asset (Sketchfab CC BY 4.0 + Poly Haven CC0 + Freesound CC0).
- `STATUS.md`: build log with measured s/frame. `checks/`: grade numbers, style check, limb/clip/prop checks, contact samples.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` → `props_fx.py` → `shots.py` → `devices.py` →
  `camera.py` (≈50 s), `hairfix.py`, `char.py` (C27 Grafter loader), `make_cheque.py`, `captions.py`, `mix_sfx.py`,
  `assemble_preview.sh`, `queue_render.py`/`range_render.py`, `package.py`, `rig_limb_check.py`.
  Plan: `blender/director/plans/HighwayHouse_v201_PLAN.md` (audited, pass 2).

## The film (VO-locked, 14 shots, ≈50 framings on one camera)
Blue-hour drone dive onto the lit house marooned inside a 6-lane elevated highway lens full of light streaks (cyan house
outline) → his face, the mug trembling as a truck roars past → day, survey stakes and a red dotted line through his front
door → the developer's hand slides the cheque, lime counter $1,000 → $200,000+ → "no" palm, stubborn peak, he tears the
cheque in two and tosses it → time-lapse: the loader buries the pieces, the embankment rises in steps, the roller lays
asphalt, the ring closes (cyan outline on the house) → the finished empty road, he looks up at the embankment, walks to the
pipe → crouch walk through the concrete pipe tunnel, palm on the wall (cyan outline on the pipe) → back home, pats the rail,
proud, thumbs-up → traffic floods in (red ring on the first car), surprise peak → wheels at the parapet, the mug on the
terrace edge as day turns to blue hour → kitchen at night: truck in the window, cyan vibration rings on the dishes and the
table, the house photo falls → he picks it up, hands on his head (sad peak) → photo into the box, out through the pipe with
the box → in the car, glance back, crane over the traffic ring (cyan outline) → driving away, regret peak, the cyan ghost of
the cheque rejoins, glows "$200,000" and dissolves upward → pull back to the car in daylight with him in the window.

## The Grafter
Reused as-is from C27 (Tripo 01a29ec3, Mixamo skeleton, IK arms, 22 face keys, mustard tee via ShirtSwap, chinos, slides).
New here: strand-level hair/moustache shading (`hairfix.py`: anisotropic strand bump, roughness and colour variation), skin
SSS and an albedo scale so lit faces land at V 0.55–0.69.

## Checks
| Check | Result |
|---|---|
| Watched every frame of the final render (26 contact pages) + per-range pages during the build | done; faults found during the build are listed in STATUS.md, all fixed |
| NL-K grade (424 preview frames, above the caption band) | luma 102 (90–120), p2 21 (8–25), p98 211 (195–220), SD 48.7 (≥48), colourfulness 47 (38–70), S 0.32 (0.30–0.48), clip 0 % |
| Face skin V (6 face shots) | 0.57–0.69 (target 0.55–0.70) |
| style_check.py | PASS 5/5 |
| Rig limb check (arm/hand vs torso/head/legs, left vs right arm, body vs ledge/walkway/table/chair/terrace; every 6th frame) | 1 frame (f1051: 5 toe vertices 2 cm into the pipe walkway, not visible) |
| clip_scan.py (pipeline) | "self" hits on 253 sampled frames: its MPFB group heuristics misread this Mixamo rig (same as C27); replaced by the rig limb check |
| limb_check.py (pipeline) | no MPFB character found on this rig (empty result); replaced by the rig limb check |
| body_prop_cross.py (pipeline) | fingers in the cheque (gripped), feet on the pipe walkway, hips/legs on the kitchen chair, hands on the box: intended contacts |
| Packed file vs preview | 6 frames re-rendered from the packed file: RMSE 0.7–2.0 % |

## Known limits (honest list for the director)
1. The DA KRAS FILMS text on the truck trailers is not readable at the framings used (no dedicated logo shot).
2. Face under the pipe's strip light (≈f1093–1099) brightens for a moment as he passes under it.
3. The S5 deck shot of the empty finished road (≈f789–830) is a 0.7 s road-only framing (the "road surrounded the property" beat).
4. In the car the regret close-ups sit in the cabin's shade (faces readable, darker than the exterior shots).
5. Box carry: the box is held mainly by his right hand at its side; the left hand rests at its corner.
6. The frame falls onto the edge of a cardboard box on the kitchen floor (≈f1831) before settling on the floor.
7. The house model is a Sketchfab single-storey house, not the two-storey south-China house from the research notes.
8. Walk cycles are keyed (no mocap available here); feet are mostly out of frame or small in frame during walks.
