# WTF-014_v202: RENDER READY (split rendering)

- File: `WTF-014_v202_60fps.blend` (packed, opens with `--factory-startup`), 1080x1920, 60 fps, **frames 1-2230** (37.17 s: VO 34.51 s + 2 s end card).
- Preview render = odd film frames only (30 fps), 540x960, Cycles 3 spp + OIDN, no motion blur, transparent bounces 24 (the monitor
  has 16 stacked graphic layers). Settings: `scripts/render_range.py`.
- Command (from this folder): `./render_range.sh START END` writes `segments/seg_START_END.mkv` (lossless FFV1).
- Measured: **~5 s per preview frame** at 4 threads (4-core container). 1115 preview frames in all.

## Suggested split (4 equal ranges, ~264 preview frames each, ~22 min each)
| Range | Film frames | Who |
|---|---|---|
| 1 | `./render_range.sh 1 527` | build session |
| 2 | `./render_range.sh 528 1055` | helper |
| 3 | `./render_range.sh 1056 1583` | helper |
| 4 | `./render_range.sh 1584 2110` | helper |

Each helper pushes `blender/WTF-014_v202/segments/seg_START_END.mkv` to branch `claude/wtf-014-v202` (git add only that file; fetch and merge first if the push is rejected).
Note: the build session started rendering ALL frames itself at 09:21 UTC (two workers from both ends), because helpers may not start (concurrency limits seen on WTF-010). Whichever finishes first is used.
