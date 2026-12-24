# RENDER_READY: WTF-006_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-006_VO.mp3`, checked by ear and transcript: word for word the
WTF_SCRIPTS.md text; words in `timing/WTF-006_VO.words.json`). Built to the VO from the start (no retime).

- File: `WTF-006_v201_60fps.blend` (88.4 MB, everything packed incl. the VO and the portal stills; opens with `--factory-startup`).
- Total range: **film frames 1–1640 @ 60 fps** (27.3 s; VO 0.00–25.96 s + tail). The preview renders every 2nd frame (odd frames)
  → **820 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frame folders are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–409 | 205 | **this build session (started)** |
| 2 | 411–819 | 205 | helper |
| 3 | 821–1229 | 205 | helper |
| 4 | 1231–1640 | 205 | helper |

Expected speed: **~8–10 s/frame with 4 CPU threads** (measured 14.6 s at f801 while 3 check jobs shared the CPU) → ~30–35 min per range.
Settings inside the script: Cycles 6 spp + OIDN, bounces 4/2/2/8, motion blur 0.5 (start), persistent data off.
If no helper picks up a range within ~20 min, this session renders it too (ranges 2–4 in order).
