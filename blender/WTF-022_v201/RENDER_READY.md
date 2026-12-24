# WTF-022_v201: ready for split preview rendering

- File: `blender/WTF-022_v201/WTF-022_v201_60fps.blend` (packed, opens with `--factory-startup`). Branch `claude/wtf-022-v201`.
- Film range: **frames 1–2100** (60 fps, 35.0 s). The preview renders the odd frames only (30 fps), 540x960, 8 spp + OIDN.
- Command: `./render_range.sh START END [THREADS]`. It writes `frames_START_END/` and `segments/seg_START_END.mkv` (FFV1 lossless).
  Blender path is `/opt/blender/blender-5.2.2-linux-x64/blender` (override with `BLENDER=`).
- Suggested split (4 equal ranges, 263 preview frames each):
  | Range | Command | Who |
  |---|---|---|
  | 1 | `./render_range.sh 1 525` | build session (me) |
  | 2 | `./render_range.sh 526 1050` | helper |
  | 3 | `./render_range.sh 1051 1575` | helper |
  | 4 | `./render_range.sh 1576 2100` | helper |
- Expected time: about 8 s per preview frame on 4 CPU threads (lab shots; macro shots about 4 s; the microscope close-ups about 12 s),
  so about 35–45 min per range.
- Push only `segments/seg_START_END.mkv` to this branch (not the frames folder).
