# RENDER_READY: WTF-003_v201 (split preview render, director protocol)

**Build is final for preview and timed to the client VO from the start** (no retime). The clamp recording is
`blender/director/vo/WTF-003_VO.mp3` (commit 4edf328; byte-identical to the old `WTF-008_VO.mp3`), 30.67 s, copied as
`WTF-003_v201_VO.mp3`. Words: `timing/WTF-003_VO.words.json`.

- File: `WTF-003_v201_60fps.blend` (94.4 MB, everything packed incl. the VO; opens with `--factory-startup`, 0 libraries).
- Total range: **film frames 1–1860 @ 60 fps** (31.0 s). The preview renders every 2nd frame (odd frames) → **930 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frame folders are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–465 | 233 | **this build session (started)** |
| 2 | 467–931 | 233 | helper |
| 3 | 933–1397 | 233 | helper |
| 4 | 1399–1860 | 231 | helper |

Expected speed: **~6–10 s/frame with 4 CPU threads** (measured at film frames 1101–1107, persistent data on; the first frame of a
run costs ~19 s) → **~30 min per range** on a 4-core container.
Settings inside the script: Cycles 3 spp + OIDN, bounces 4/2/2/8, camera/object motion blur 0.5 (start; deformation blur off),
persistent data on.

**Done (03:15 UTC):** all four segments are in `segments/` (rendered by this session; the helper sessions never started).
