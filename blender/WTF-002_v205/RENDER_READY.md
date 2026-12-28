# WTF-002_v205: RENDER READY (split rendering)
- File: `WTF-002_v205_60fps.blend` (packed, opens with `--factory-startup`). Film frames 1–2590; preview renders the odd frames.
- `./render_range.sh START END` (from blender/WTF-002_v205) → `segments/seg_START_END.mkv` (ffv1, LFS). Push only the .mkv.

| Range | START | END |
|---|---|---|
| 1 | 1 | 647 |
| 2 | 649 | 1295 |
| 3 | 1297 | 1943 |
| 4 | 1945 | 2590 |
