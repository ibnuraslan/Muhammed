# WTF-017_v201: ready for split rendering

- File: `WTF-017_v201_60fps.blend` (31.9 MB, everything packed, opens with `--factory-startup`; commit with this file or later).
- Total film range: **1–2140** (60 fps). The preview renders the **odd** frames only (30 fps): 1070 frames.
- Command (run from `blender/WTF-017_v201`): `./render_range.sh START END` → `segments/seg_START_END.mkv` (lossless ffv1, 540×960),
  exact preview settings (6 spp + OIDN, motion blur 0.3, CPU compositor grade). Env: `WORKERS` (2), `THREADS` (2).
- Suggested split (4 equal ranges of ~268 preview frames):
  | Range | START | END | Who |
  |---|---|---|---|
  | 1 | 1 | 535 | this session (started immediately) |
  | 2 | 537 | 1071 | helper |
  | 3 | 1073 | 1607 | helper |
  | 4 | 1609 | 2140 | helper |
- Expected time: ~12 s per frame per 3-thread worker measured here (≈ 6–8 s/frame with 2×2-thread workers on a 4-core box),
  so ≈ 30–40 min per range.
- Push the segment to `segments/` on branch `claude/wtf-017-v201` (Git LFS, `*.mkv` is tracked by .gitattributes). Do not push frames.
- If no helper picks up a range, this session renders it after range 1 (chain).
- DONE (11:30 UTC): all ranges rendered, fix frames re-rendered from the final package and spliced; see README.md.
