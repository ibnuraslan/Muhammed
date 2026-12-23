# ESC-002_v201: RENDER READY (split rendering, director protocol Dec 24)

- File: `ESC-002_v201_60fps.blend` (40.3 MB, everything packed incl. the client VO; opens with `--factory-startup`; no libraries).
  Already retimed to the client VO (`ESC-002_v201_VO.mp3`, 44.43 s): **film frames 1–2742** (45.7 s at 60 fps).
- Script: `./render_range.sh START END` (from this folder or the repo root). Renders the odd film frames START..END at the exact
  preview settings (540×960, 6 spp + OIDN, motion blur, compositor labels/grade) and writes the lossless segment
  `segments/seg_START_END.mkv` (FFV1, 30 fps). Push only the .mkv to `segments/` on `claude/esc-002-v201`.
- **Split into 4 equal ranges (343 preview frames each):**
  1. `./render_range.sh 1 685`      (rendered by this session)
  2. `./render_range.sh 687 1371`
  3. `./render_range.sh 1373 2057`
  4. `./render_range.sh 2059 2742`
- Expected speed: 12–17 s per preview frame on a 4-core cloud CPU (measured here) → ≈70–95 min per range.

**Fix 23:31 UTC (commit 8c74733):** `scripts/range_render.py` in the first push (e32183c) failed at start-up (NameError). Pull 8c74733 or
later before rendering. Tested on the packed file: frame 1201 renders clean (23.7 s at 4 threads, 540×960).
