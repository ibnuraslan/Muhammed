# WTF-002_v201: RENDER READY (split rendering, director protocol Dec 24)
- File: `WTF-002_v201_60fps.blend` (76.6 MB, everything packed incl. the client VO; opens with `--factory-startup`; test frames OK). **Use the version from commit "style grade" or later**; earlier pushes failed the style gate (grey, flat) or had the feet touching the slab.
- Built to the client VO from the start (WTF002_VO.mp3, 43.0 s, transcript = script word for word). Film frames **1–2590** at 60 fps;
  the preview renders the **odd** frames (30 fps) → 1295 preview frames.
- Command (from `blender/WTF-002_v201/`): `./render_range.sh START END` → PNGs in `segments/frames_START_END/` and the lossless
  segment `segments/seg_START_END.mkv` (ffv1). Env overrides: `BLENDER` (default /opt/blender/blender-5.2.2-linux-x64/blender),
  `WORKERS` (2), `THREADS` (2), `SPP` (6, the preview setting; do not change).
- Push only `segments/seg_START_END.mkv` to `claude/wtf-002-v201` (not the PNG folder).

| Range | START | END | preview frames | who |
|---|---|---|---|---|
| 1 | 1 | 647 | 324 | this session (rendering now) |
| 2 | 649 | 1295 | 324 | helper |
| 3 | 1297 | 1943 | 324 | helper |
| 4 | 1945 | 2590 | 323 | helper |

Measured on the 4-core cloud CPU (packed file, factory startup, 540×960, 6 spp + OIDN, motion blur 0.3):
8–19 s per frame per 2-thread worker (≈ 14 s average) → ≈ 7 s per frame with 2 workers → **≈ 40 min per range**.
