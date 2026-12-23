# RENDER_READY: CantBlink_v201 (split rendering, director protocol)

- File: `CantBlink_v201_60fps.blend` (packed, opens with factory startup; re-packaged 23:20 UTC from the seating-fixed build
  film_r11). Checked: frames rendered from this file match this session's preview frames in every set (RMSE 0.9–3.0 / 255).
- Script: `bash render_range.sh START END` (from this folder). It renders the ODD film frames START..END (30 fps preview) at
  540x960, 6 spp + OIDN, motion blur, compositor on CPU (the exact preview settings, via `scripts/range_render.py`),
  checks the frame count and writes `segments/seg_START_END.mkv` (ffv1, lossless, 30 fps). `THREADS` / `BLENDER` env vars are optional.
- Push only `segments/seg_START_END.mkv` (not the frames folder) to branch `claude/cant-blink-v201`.
- Total film range 1–2290 (1145 preview frames). Frames already rendered here: everything except 631–1079 and 2029–2261.
- Expected cost: ~26 s per frame per 2-thread worker on a 4-core container (≈13 s/frame with 4 threads).

## Split of the REMAINING frames
| Range | Frames | Who |
|---|---|---|
| 631–709 and 2029–2129 | 40 + 51 | this session (already rendering) |
| **711–789** | 40 | helper 1 |
| **791–939** | 75 | helper 2 |
| **941–1079** | 70 | helper 3 |
| **2131–2261** | 66 | helper 4 |

If a helper does not deliver, this session's queue continues into that range (no gap). After the segments land: lossless
concat, VO + SFX + captions, watch every frame, 2K, push.

Note: the .blend pushed at 21:30 had swapped bedroom/OR asset textures (a packaging bug, now fixed in `scripts/package.py`)
and predates the seat fixes. Do not use it.

## Update 23:22 UTC
No helper sessions are available (account session limit), so this session renders all remaining ranges itself (2 queue workers,
same settings). Progress: 815/1145 preview frames. ETA ~00:45 UTC, then join, watch every frame, 2K, package, push.
