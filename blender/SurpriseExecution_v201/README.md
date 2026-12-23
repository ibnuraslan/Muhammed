# SurpriseExecution_v201: C24 "He Used Logic To Prove He Couldn't Be Executed"

**Status: built; preview watched start to finish by the build session. NOT client-approved — director review first.**
Nothing has been sent to the client.

## Files
- `SurpriseExecution_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–3270**). See `SETTINGS.md`.
- `SurpriseExecution_v201_preview.mp4`: 540×960 30 fps preview with the client VO, SFX and the fixed-style captions (every 2nd frame).
- `SurpriseExecution_v201_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `SurpriseExecution_v201_VO.mp3`: the client VO. `CREDITS.md`: assets + sounds. `STATUS.md`: build log.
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
