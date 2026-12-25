# WTF-010_v203: RENDER READY (split rendering)

- File: `WTF-010_v203_60fps.blend` (packed, opens with `--factory-startup`), 1080x1920, 60 fps, **frames 1-2085**.
- Preview render = odd film frames only (30 fps), 540x960, Cycles 3 spp + OIDN, no motion blur (00:45 change: same look, ~45% of the cost). Settings are in `scripts/render_range.py`.
- Command (from this folder): `./render_range.sh START END` writes `segments/seg_START_END.mkv` (lossless FFV1).
- Measured: **~6 s per preview frame** at 4 threads (4-core container). 1043 preview frames in all.

## Suggested split (4 equal ranges, ~261 preview frames each, ~52 min each at 12 s/frame)
| Range | Film frames | Who |
|---|---|---|
| 1 | `./render_range.sh 1 521` | build session (me) |
| 2 | `./render_range.sh 522 1043` | helper |
| 3 | `./render_range.sh 1044 1565` | helper |
| 4 | `./render_range.sh 1566 2085` | helper |

Each helper pushes `blender/WTF-010_v203/segments/seg_START_END.mkv` to branch `claude/wtf-010-v201`
(git add only that file; pull/merge first if the push is rejected).
Range starts are odd (1, 522 -> first odd frame 523, 1044 -> 1045, 1566 -> 1567), so no frame is rendered twice and none is skipped.
