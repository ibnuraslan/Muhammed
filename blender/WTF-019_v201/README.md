# WTF-019_v201 "Orcas Smashing a Sunfish"
Vertical 1080x1920, 60 fps, Cycles, one continuous camera, built to the client VO (`WTF-019_v201_VO.mp3`, 28.9 s).
Plan: `blender/director/plans/WTF-019_PLAN.md`. Build: `scripts/build.py` (one script: set, animals, FX, MAIN, camera, VO strip).
Status: see STATUS.md and `blender/briefs/FINAL_PACKAGES.md` (ON HOLD until the preview is watched and approved).

- `WTF-019_v201_60fps.blend`: RenderStreet-ready package (all packed). Range **1-1855**. Settings: SETTINGS.md. Credits: CREDITS.md.
- Preview: `review/WTF-019_v201_preview.mp4` (540x960, 30 fps, VO + SFX + captions + end-card credit line).
- Split render: `render_range.sh START END` (see RENDER_READY.md); post: `scripts/captions.py`, `scripts/sfx.py`, `scripts/assemble_segments.sh`.
- Rebuild: `blender -b --factory-startup --python scripts/build.py -- Main_rig.blend WTF-019_v201_60fps.blend` (Main_rig.blend = MAIN extracted
  from the WTF-012 v201 package with `extract_rig.py` logic, hair fix included).
