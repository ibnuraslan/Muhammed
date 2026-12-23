# ESC-001_v201: RENDER READY (split rendering, director protocol Dec 24)
- File: `ESC-001_v201_60fps.blend` (93 MB, everything packed incl. the client VO; opens with `--factory-startup`, test frame OK).
- Retimed to the client VO (`ESC001_VO.anchors.json`, VO 55.33 s). Film frames **1–3374** at 60 fps; the preview renders the
  **odd** frames (30 fps) → 1687 preview frames.
- Command (from `blender/ESC-001_v201/`): `./render_range.sh START END` → PNGs in `segments/frames_START_END/` and the lossless
  segment `segments/seg_START_END.mkv` (ffv1). Env overrides: `BLENDER` (default /opt/blender/blender-5.2.2-linux-x64/blender),
  `WORKERS` (2), `THREADS` (2), `SPP` (6, the preview setting; do not change).
- Push only `segments/seg_START_END.mkv` to `claude/esc-001-v201` (not the PNG folder).

| Range | START | END | preview frames | who |
|---|---|---|---|---|
| 1 | 1 | 843 | 422 | this session (rendering now) |
| 2 | 845 | 1687 | 422 | helper |
| 3 | 1689 | 2531 | 422 | helper |
| 4 | 2533 | 3374 | 421 | helper |

Expected cost on a 4-core cloud CPU: ≈ 24 s per frame per 2-thread worker → ≈ 12 s per frame with 2 workers → ≈ 85 min per range.
