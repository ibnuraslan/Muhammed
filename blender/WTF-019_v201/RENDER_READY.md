# RENDER_READY: WTF-019_v201 "Orcas Smashing a Sunfish" (split preview render, director protocol)

**Build is final for preview and was built to the client VO from the start** (`blender/director/vo/WTF-019_VO.mp3`, 28.9 s;
transcript `timing/WTF-019_VO.words.json`, 90 words, matches the script word for word). No retime needed.

- File: `WTF-019_v201_60fps.blend` (everything packed incl. the VO; opens with `--factory-startup`, no libraries).
- Total range: **film frames 1-1855 @ 60 fps** (30.9 s = VO 0.00-28.62 s + a 2 s moving end card). The preview renders every 2nd
  frame (odd frames) -> **928 frames @ 30 fps**, 540x960.
- Render a range: `./render_range.sh START END` -> `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1-463 | 232 | **this build session (started)** |
| 2 | 465-927 | 232 | helper (else this session, `scripts/range_queue.sh`) |
| 3 | 929-1391 | 232 | helper (else this session) |
| 4 | 1393-1855 | 232 | helper (else this session) |

Expected speed: **~7.5 s/frame with 4 CPU threads** (measured on test frames at these settings) -> ~30 min per range.
Settings inside the script: Cycles 8 spp + OIDN, bounces 4/2/2, transmission 4, transparent 8, persistent data on.
