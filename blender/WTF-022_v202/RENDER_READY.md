# WTF-022_v202: split preview rendering

- File: `WTF-022_v202_60fps.blend` (packed, opens with `--factory-startup`). Film frames **1–2100** (60 fps, 35.0 s).
- `./render_range.sh START END [THREADS]` renders odd frames (30 fps preview) at 540x960, 8 spp + OIDN, and writes
  `segments/seg_START_END.mkv` (FFV1, lossless). Blender: `/opt/blender/blender-5.2.2-linux-x64/blender` (or `BLENDER=`).
- Suggested 4-way split: `1 525`, `526 1050`, `1051 1575`, `1576 2100` (263 preview frames each).
- Measured: ~14 s/frame on 2 threads for lab shots, ~5 s for macro shots (~25–35 min per range on 4 threads).
- Status: no helper sessions could be reached from this session, so it renders `1 1050` and `1051 2100` itself in parallel.
