# RENDER_READY: WTF007_v204 (split rendering, director protocol)

- File: `WTF007_v204_60fps.blend` (packed, 85 MB, opens with `--factory-startup`, 0 libraries, 0 unpacked images, VO packed).
- Script: `bash render_range.sh START END` (from this folder). It renders the ODD film frames START..END (the 30 fps preview) at
  540x960, 5 spp + OIDN, no motion blur, compositor on CPU (exact preview settings, `scripts/range_render.py`), checks the
  frame count and writes `segments/seg_START_END.mkv` (ffv1, lossless, 30 fps). `THREADS` / `BLENDER` env vars are optional.
- Push only `segments/seg_START_END.mkv` (not the frames folder) to branch `claude/wtf-007-v201`.
- Total film range 1-1800 (900 preview frames).
- Expected cost on a 4-core container: ~5-6 s per preview frame with 4 threads (macro-eye frames ~6 s, rooms ~5 s, cutaway ~3 s).

## Suggested split (4 equal ranges)
| Range | Preview frames | Who |
|---|---|---|
| **1-449** | 225 | this session (rendering now) |
| **451-899** | 225 | helper 1 (this session continues into it if no helper) |
| **901-1349** | 225 | helper 2 |
| **1351-1800** | 225 | helper 3 |

If a helper does not deliver, this session's queue continues into that range (no gap). After the segments land: lossless
concat, VO + SFX + captions, watch every frame, 2K, push.

## Update 02:25 UTC
No helper sessions delivered segments, so this session rendered all four ranges itself (2–3 local workers), plus the re-render
ranges after each fix round. All 900 preview frames are from packages whose changes were confined to the re-rendered ranges;
sample frames re-rendered from the final file match (RMSE ≤ 1.8/255). Preview + 2K assembled, watched, pushed.
