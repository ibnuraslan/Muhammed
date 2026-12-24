# RENDER_READY: WTF-012_v201 (split preview render, director protocol)

**Build is final for preview and was built to the client VO from the start** (`blender/director/vo/WTF-012_VO.mp3`, commit 63c011ce,
33.9 s; transcript `timing/WTF-012_VO.words.json`, matches the script word for word). No retime needed.

- File: `WTF-012_v201_60fps.blend` (58.8 MB, everything packed incl. the VO and the game atlas; opens with `--factory-startup`, no libraries, no missing images).
- Total range: **film frames 1-2077 @ 60 fps** (34.6 s: VO 0.00-33.36 s + tail). The preview renders every 2nd frame (odd frames)
  -> **1039 frames @ 30 fps**, 540x960.
- Render a range: `./render_range.sh START END` -> `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1-519 | 260 | **this build session (started)** |
| 2 | 521-1039 | 260 | helper |
| 3 | 1041-1559 | 260 | helper |
| 4 | 1561-2077 | 259 | helper |

Expected speed: **~10 s/frame with 4 CPU threads** (measured on the packed file, film frame 1300, factory startup) -> ~45 min per range.
Settings inside the script: Cycles 6 spp + OIDN, bounces 4/2/2/8, motion blur 0.5 (start), persistent data on.
