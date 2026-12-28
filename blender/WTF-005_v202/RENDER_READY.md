# RENDER_READY: WTF-005_v202 (director full audit, Dec 28; split preview render)
- File: `WTF-005_v202_60fps.blend` (packed, factory-startup safe). **Film frames 1–1740 @ 60 fps**; preview = odd frames → 870 @ 30 fps, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1). Push only the .mkv.

| Range | Film frames | Who |
|---|---|---|
| 1 | 1–435 | this build session |
| 2 | 437–871 | helper |
| 3 | 873–1307 | helper |
| 4 | 1309–1740 | helper (or this session after range 1) |

Expected ~15–25 s/frame on 4 CPU threads (lab ~15, micro ~20–25).
