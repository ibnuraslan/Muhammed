# RENDER_READY: WTF-004_v201 (split rendering, director protocol)

**File re-packaged at 00:13 UTC (commit after 974f21b). The .blend pushed at 00:00 rendered the river with the wrong HDRI (packaging bug, fixed in scripts/package.py). Use only the current file.**

- File: `WTF-004_v201_60fps.blend` (89 MB, everything packed incl. the VO; opens with `--factory-startup`).
- Script: `bash render_range.sh START END` (run from this folder). It renders the ODD film frames START..END (the 30 fps preview)
  at 540x960, 4 spp + OIDN, motion blur, compositor on CPU (`scripts/range_render.py`), checks the frame count, and writes
  `segments/seg_START_END.mkv` (ffv1, lossless, 30 fps). Optional env vars: `THREADS` (default nproc), `BLENDER`.
- Push ONLY `segments/seg_START_END.mkv` to branch `claude/wtf-004-v201` (frames folders are git-ignored).
- Total film range: **1–2010** (1005 preview frames). The VO's last word ends at 32.46 s (f1949).
- Measured on this 4-core container with 4 threads: river 10 s/frame, clinic 15 s/frame, eye macro 13 s/frame (4 spp).
  Expect about 12 s per frame, so about 50 min per range below.

| Range | Preview frames | Who |
|---|---|---|
| **1–503** | 252 | this build session (started at once) |
| **505–1005** | 251 | helper 1 |
| **1007–1507** | 251 | helper 2 |
| **1509–2010** | 251 | helper 3 |

If a range has no segment by the time this session's own range finishes, this session renders it as well (no gap).
After all segments land: lossless concat, VO + SFX + captions, watch every frame, fix ranges, 2K, push.

## DONE 04:12 UTC
All four segments are in segments/ (rendered by this session; no helpers were available). The preview is assembled and watched.
