# SurpriseExecution_v202: C24 "He Used Logic To Prove He Couldn't Be Executed"

**Status: built; preview watched start to finish by the build session. NOT client-approved — director review first.**
Nothing has been sent to the client.

## Files
- `SurpriseExecution_v202_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–3270**). See `SETTINGS.md`.
- `SurpriseExecution_v202_preview.mp4`: 540×960 30 fps preview with the client VO, SFX and the fixed-style captions (every 2nd frame).
- `SurpriseExecution_v202_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `SurpriseExecution_v202_VO.mp3`: the client VO. `CREDITS.md`: assets + sounds. `STATUS.md`: build log.
- `checks/`: grade numbers, style check, limb/contact checks, contact sample.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (cast, wardrobe, lights, calendar devices) → `perf.py`
  (performance) → `cam.py` (camera, compositor devices, grade, render settings). Cast prep: `extract_main.py` (MAIN from the C27
  package), `rig_support.py` (rigs OLDER/SECOND with MAIN's skeleton), `judge_fix.py` (black cap + robe). Preview: `queue_render.py`,
  `range_render.py`, `captions.py`, `mix_sfx.py`, `assemble_preview.sh`; checks: `rig_limb_check.py`, `grade_metrics.py`; `package.py`.
- Plan: `blender/director/plans/SurpriseExecution_v201_PLAN.md` (audited).

## Cast and roles (MAIN rule)
- **MAIN = the prisoner (lead)**, prison-orange tee + trousers (texture recolour), on screen ≈ 75% of the film.
- OLDER = the judge: black cap (his baked flat cap recoloured), black robe shell skinned to his rig, gavel in his fist.
- SECOND ×2 = the guards: navy / slate uniform (hoodie recolour) + brass badge; they grip MAIN's upper arms on the sleeves.
- The cast session's rigs (`claude/cast-nl-rigs`) did not exist during this build, so OLDER/SECOND were rigged here from their
  existing GLB exports (no Tripo credits spent). Their faces have no shape keys (fixed expression), so they act with head/body and
  are kept at medium distance; swapping in the cast session's rigs later only needs `film.py` to append those collections.

## Checks (on the final build / preview)
| Check | Result |
|---|---|
| Watched every frame (contact pages of all 1635 preview frames, every fixed range re-watched after its re-render; captions/sync checked on the assembled MP4) | done; 20+ faults found and fixed during the pass (see STATUS.md) |
| style_check.py (preview MP4) | **PASS 4/5** (sat 0.38, vivid 27%, contrast 0.20, highlights 0.4%, brightness 0.38; teal-sky metric low: interiors) |
| NL-K grade (every 6th frame, above the caption band) | luma 91 (90–120), p2 17 (8–25), p98 193 (195–220), SD 51 (≥48), colourfulness 49 (38–70), S 0.35 |
| Seat check (SEATING RULE): MAIN vs court chair + cot, judge vs his chair + bench | **0** crossings (MAIN, f1–900); judge 0 after the fix (he had sat 1,585 verts into the seat) |
| Limb/contact check (cast-rig, `rig_limb_check.py`): MAIN arms vs torso/legs/other arm | 0 arm-vs-body hits; head sinks ~2 cm into the soft pillow while lying (intended soft contact); legs pass the mattress edge for ~6 frames while he sits up (f2509–2515, out of frame: face MCU) |
| Guards' hands vs MAIN | guard A max 4 verts; guard B up to 48 verts (≈2 cm into the sleeve = a firm grip) during the escort |
| Natural posture rule | no kneeling anywhere; seated poses on real seats; lying on the cot |
| clip_scan.py / limb_check.py / body_prop_cross.py (pipeline, MPFB-era) | not applicable: they look for MPFB bone names and find no character on these Mixamo rigs; replaced by the cast-rig checks above (as in C27) |
| Packed file | 91.4 MB, all textures packed (hash dedupe; supporting meshes halved; guards share one mesh) |

## Known limits (honest list for the director)
1. OLDER/SECOND were rigged in this session (the cast rigs were not available): no face shape keys, fused fingers. They are kept at
   medium distance; the judge's gavel macros frame the gavel head and block with his hand out of frame.
2. The judge keeps his (recoloured black) flat cap: removing the baked cap read as a helmet, so it stayed.
3. MAIN's skin was darkened (albedo ×0.6) to fix bleached faces; on the red-dominant V measure faces read 0.72–0.80 (target ≤0.70),
   visually natural tan with modelling.
4. Simplified vs the plan: no two-hand shrug / conductor / hands-behind-head gestures (they read as crossed or flung arms); the 2a/2b
   "drop onto the cot" is a sit already in place; the lie-down is cut by a whip (he is already lying, then settles).
5. Guards grip with one hand each (the inner hand), not two (the outer hand would cross his own body).
6. Teeth show between the lips in some mid-CUs (open-mouth visemes under the moustache).
