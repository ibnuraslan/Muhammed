# ESC-003 v201: RENDER READY (split preview render)

- Packed file: `ESC-003_v201_60fps.blend` (62 MB, all assets packed, opens with `--factory-startup`, no missing images, VO strip at f19).
- Film range on the VO timing: **frames 1-4843** (60 fps). The preview is every 2nd frame (odd film frames) = 30 fps, **2422 frames**.
- Script: `./render_range.sh START END [THREADS]` -> PNG frames in `segments/frames_START_END/`, then a lossless segment
  `segments/seg_START_END.mkv` (ffv1, 30 fps). Settings inside the script: 540x960, 2 spp + OIDN, no motion blur, compositor on CPU.
  Needs Blender 5.2.2 at /opt/blender/blender-5.2.2-linux-x64/blender (or BLENDER=...) and ffmpeg.

| Range | Frames | Preview frames | Who |
|---|---|---|---|
| R1 | 1-1211 | 606 | **this session (rendering now)** |
| R2 | 1213-2423 | 606 | helper |
| R3 | 2425-3635 | 606 | helper |
| R4 | 3637-4843 | 604 | helper |

Expected render time on a 4-core container: ~6 s per preview frame with one process at 4 threads (measured 8.3-9.9 s at 2 threads),
so ~60-70 min per range. Push only `segments/seg_START_END.mkv` (not the PNG folder) to `claude/esc-003-v201`.
