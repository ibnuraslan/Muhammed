# RENDER_READY: WTF-008_v201 (split preview render, director protocol)

**Built to the client VO from the start** (no retime): `blender/director/vo/WTF-008_VO.mp3` (36.83 s, checked by transcription:
it matches the WTF_SCRIPTS.md text word for word). Transcript `timing/WTF-008_VO.words.json`. Plan `blender/director/plans/WTF-008_PLAN.md`.

- File: `WTF-008_v201_60fps.blend` (92.9 MB, everything packed incl. the VO; opens with `--factory-startup`, 0 libraries).
- Total range: **film frames 1–2300 @ 60 fps** (38.33 s). The preview renders every 2nd frame (odd frames) → **1150 frames @ 30 fps**, 540×960.
- Render a range: `THREADS=4 ./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–575 | 288 | this build session (done ~00:45) |
| 2 | 577–1151 | 288 | this build session (no helpers started) |
| 3 | 1153–1727 | 288 | this build session |
| 4 | 1729–2300 | 286 | this build session |

Expected speed: **~11 s/frame with 4 CPU threads** (measured, film frame 1101) → ~53 min per range on a 4-core container.
Settings inside the script (+ the compositor style grade stored in the file, CPU compositor): Cycles 6 spp + OIDN, bounces 4/2/2/8, motion blur 0.5 (start), persistent data on, JPEG q95 → ffv1.
