# RENDER_READY: WTF-020_v202 (split preview render)

v202 = all fixes from the client changes (Dec 28) + the director's full audit. Timed to the client VO (same as v201).
- File: `WTF-020_v202_60fps.blend` (md5 0a265137266bf3a7d59835ec54592fc6, 31.1 MB, packed incl. the VO, opens with `--factory-startup`).
- Range: **film frames 1–1980 @ 60 fps**; preview = every 2nd frame (odd) → 990 frames @ 30 fps, 540×960.
- `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv.

| Range | Film frames | Who |
|---|---|---|
| 1 | 1–495 | this build session |
| 2 | 497–991 | helper |
| 3 | 993–1487 | helper |
| 4 | 1489–1980 | helper (or this session after range 1) |

Expected speed (4 CPU threads, 540×960 8 spp): ~10–13 s/frame → ~45–55 min per range.
