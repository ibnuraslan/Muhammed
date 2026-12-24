# FIC-004 v203: RENDER READY (split preview rendering)

- **File:** `FIC-004_v203_60fps.blend` (**use the version from commit 2db264a (23:42 UTC) or later**: it hides the teeth and darkens the mouth interior, which fixes a lip-slit glitch on the hook frame; 94.6 MB, everything packed, opens with `--factory-startup`). It is retimed to the client VO
  (`FIC-004_v203_VO.mp3`, 52.35 s). Scene range f1–3216 at 60 fps.
- **Preview:** odd film frames only (30 fps), 540×960, 6 spp + OIDN, motion blur, compositor grade.
- **Script:** `./render_range.sh START END`, run from `blender/FIC-004_v203/`. It renders PNG frames and encodes a lossless FFV1 segment to
  `segments/seg_START_END.mkv`.
- **Total:** 1608 preview frames (f1, f3, … f3215).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–803 | 402 | this session (done 00:55 UTC; f559–722 re-rendered after camera patch 1) |
| 2 | 805–1607 | 402 | helper |
| 3 | 1609–2411 | 402 | helper |
| 4 | 2413–3215 | 402 | helper |

- **Expected speed:** 10–17 s/frame on a 4-core CPU container (measured: clinic ~10 s, street/penthouse ~16 s). That is about 1.5–1.9 h per range.
- **Push:** each helper pushes the parts `segments/seg_START_END_pNN.mkv` (180 frames each; one 402-frame FFV1 file is about 130 MB, over GitHub's 100 MB limit). If you rendered with an older script, split it with `ffmpeg -i seg.mkv -c copy -f segment -segment_frames 180,360 -reset_timestamps 1 seg_START_END_p%02d.mkv`. Push them to branch `claude/fic-004-v201`. Push only the segment, not the PNG frames.
- After the segments land, this session concatenates them losslessly, adds the VO, SFX and captions, watches every frame, re-renders any faulty
  range, and makes the 2K.

**Update Dec 24 (09:00 UTC):** all four ranges are rendered locally and the preview is assembled from them. The repository is near its GitHub size quota, so the segments are no longer pushed (`segments/` is gitignored, and the stale pre-sky-fix parts were removed from the branch tip). No helper renders are needed for the preview. The packed blend and `render_range.sh` still reproduce every segment.
