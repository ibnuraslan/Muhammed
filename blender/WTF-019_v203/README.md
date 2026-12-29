# WTF-019_v203 "Orcas Smashing a Sunfish"
Vertical 1080x1920, 60 fps, Cycles, one continuous camera, built to the client VO (`WTF-019_v203_VO.mp3`, 28.9 s).
Plan: `blender/director/plans/WTF-019_PLAN.md`. Build: `scripts/build.py` (one script: set, animals, FX, MAIN, camera, VO strip).
Status: v203 = client rule (no logo/end card, small credit) + director full audit (STATUS.md). ON HOLD until the director re-watches.

- `WTF-019_v203_60fps.blend`: RenderStreet-ready package (all packed). Range **1-1855**. Settings: SETTINGS.md. Credits: CREDITS.md.
- Preview: `review/WTF-019_v203_preview.mp4` (540x960, 30 fps, VO + SFX + captions + end-card credit line).
- Split render: `render_range.sh START END` (see RENDER_READY.md); post: `scripts/captions.py`, `scripts/sfx.py`, `scripts/assemble_segments.sh`.
- Rebuild: `blender -b --factory-startup --python scripts/build.py -- Main_rig.blend WTF-019_v203_60fps.blend` (Main_rig.blend = MAIN extracted
  from the WTF-012 v201 package with `extract_rig.py` logic, hair fix included).

## Render check: PASS (11:52 UTC, Dec 24)
Exact packed file, `--factory-startup`: 0 libraries, 0 unpacked images, 1080x1920 @ 100 %, 60 fps, range 1-1855, camera `Camera`, VO strip present.
Full-res frames 1 / 928 / 1855 rendered at the delivery settings (64 spp adaptive + OIDN): 121 s / 84 s / 88 s on 4 CPU threads
(`checks/render_check_f*.jpg`), none black, empty or pink. (Above the 60 s/frame farm target on this 4-core box; a farm node is faster.)
