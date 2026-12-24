# WTF-011_v201: RENDER READY (split preview render, director protocol)
- File: `blender/WTF-011_v201/WTF-011_v201_60fps.blend.part0` + `.part1` (+ `.sha256`): the packed 177.9 MB .blend split under
  GitHub's 100 MB limit; `render_range.sh` reassembles it to /tmp and verifies the checksum. Factory-startup clean, built straight to the
  client VO (`WTF-011_v201_VO.mp3`, 34.69 s; confirmed by transcription to match the script word for word), so no retime is needed.
- Script: `bash blender/WTF-011_v201/render_range.sh START END` (odd frames START..END, 540x960, 3 spp + OIDN, no motion blur,
  preview bounces, compositor devices + grade on) -> `blender/WTF-011_v201/segments/seg_START_END.mkv` (ffv1, 30 fps). Push only the .mkv.
- Total range: film frames **1-2172** (60 fps); the preview = odd frames 1-2171 = **1086 frames** at 30 fps.
- Split into 4 equal ranges (each start odd):
  | Range | Frames | Preview frames | Who |
  |---|---|---|---|
  | 1 | 1-543 | 272 | this session (rendering now) |
  | 2 | 545-1087 | 272 | helper |
  | 3 | 1089-1631 | 272 | helper |
  | 4 | 1633-2171 | 270 | helper |
- Expected speed: ~7.5 s/frame on 4 CPU threads (measured on this build), ~5-6 s/frame effective with the script's 2 processes
  -> ~25-30 min per range on a 4-core container.
- Smoke-tested end to end on 2169-2171 (checksum OK, 2/2 frames, ffv1 540x960).

## Update 02:55 UTC
- No helper segments arrived; this session rendered every range itself. Several fixes landed after this file was first written, so the
  segments in `segments/` come from successive packages: each range was re-rendered (or patched) from the package that fixed what it shows.
  The delivered package (sha256 1dbd10de...) contains every fix. Segments: seg_1_543, seg_545_1087, seg_1089_1179, seg_1181_1631, seg_1633_2171.
