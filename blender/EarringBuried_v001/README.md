# EarringBuried v001 (status: FINAL v1 — client order; style gate 3/5 noted in NEG_TEST.md)

Vertical macro explainer, 1080x1920, 60 fps, Cycles, one continuous camera, retimed to the client VO (24.11 s, frames 1-1448).
Script: the competitor's original script, verbatim (client decision). Plan: blender/director/plans/EarringBuried_PLAN.md.

## Files
- `EarringBuried_v001_60fps.blend` (md5 77be6361...): packed package (texture + VO). Render settings in SETTINGS.md.
- `review/full_v1.mp4`: the watched preview, 540x960 30 fps, VO + fixed-style captions. Rendered from this exact package.
- `review/EarringBuried_v001_2K_upscale_1440x2560_30fps.mp4`: Lanczos upscale of the preview frames, captions re-burned at 2K, VO.
- TIMING.md (sentences, captions, beats, outline events; VO retime), captions.json, vo/ (VO, word timings, anchors).
- NEG_TEST.md (NEG test + gate results), STATUS.md (hourly log), CREDITS.md, scripts/ (rebuild from the Tripo GLB:
  01_prep_bust -> 02_build -> 03_anim -> retime_to_vo -> 04_pack; checks: camera_check, clearance_check; video: make_videos.sh).

## Known open items
- style_check 3/5 (contrast and teal presence low); NL-K luma 129 / sd 39 / S 0.52 out of target. A stronger-contrast grade needs a full re-render.
- Logo: no natural surface exists in this macro film and production rules forbid an overlay; not included.
- Final samples are 96 (adaptive 0.03) for quality; lower to 64 to cut farm cost if needed (noise only).
- No render check at 1080x1920 on full samples was run here (4 CPU cores: ~20 min per frame).
