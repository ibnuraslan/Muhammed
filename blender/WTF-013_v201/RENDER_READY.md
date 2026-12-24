# WTF-013_v201: RENDER READY (split rendering, director protocol Dec 24)
- File: `WTF-013_v201_60fps.blend` (31.8 MB, everything packed incl. the client VO; opens with `--factory-startup`; test frames OK).
- Built to the client VO from the start (WTF013_VO.mp3, 26.59 s, transcript = script word for word, 87 words). Film frames **1–1700**
  at 60 fps (28.33 s: the last word ends at 26.34 s, then 2 s of moving film under the credit panel); the preview renders the **odd**
  frames (30 fps) → 850 preview frames.
- Command (from `blender/WTF-013_v201/`): `./render_range.sh START END` → PNGs in `segments/frames_START_END/` and the lossless
  segment `segments/seg_START_END.mkv` (ffv1). Env overrides: `BLENDER` (default /opt/blender/blender-5.2.2-linux-x64/blender),
  `WORKERS` (2), `THREADS` (2), `SPP` (6, the preview setting; do not change).
- Push only `segments/seg_START_END.mkv` (Git LFS, see .gitattributes) to `claude/wtf-013-v201` (not the PNG folder).

| Range | START | END | preview frames | who |
|---|---|---|---|---|
| 1 | 1 | 425 | 213 | this session (done) |
| 2 | 427 | 851 | 213 | this session (done) |
| 3 | 853 | 1275 | 212 | this session (done) |
| 4 | 1277 | 1700 | 212 | this session (done) |

Measured on the 4-core cloud CPU (packed file, factory startup, 540×960, 6 spp + OIDN, motion blur 0.3):
4.5–6 s per frame with one 4-thread worker → **≈ 20 min per range**. If no helper has pushed a range by the time this
session's chain reaches it, this session renders it too (chain 1 → 4 → 3 → 2, skipping any segment already on the branch).
