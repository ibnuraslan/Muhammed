# RENDER_READY: WTF-020_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-020_VO.mp3`; transcript `timing/WTF-020_VO.words.json`,
faster-whisper small.en: 100 words, 0.00–32.06 s, matches the WTF2_SCRIPTS.md text word for word).

- File: `WTF-020_v201_60fps.blend` (md5 64246ea2693c6e790894ce3dc1f0c72f, 30.9 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries;
  wriggle drivers are simple expressions, so no script auto-run is needed).
- Total range: **film frames 1–1980 @ 60 fps** (33.0 s). The preview renders every 2nd frame (odd frames) → **990 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–495 | 248 | **this build session (started)** |
| 2 | 497–991 | 248 | helper |
| 3 | 993–1487 | 248 | helper |
| 4 | 1489–1980 | 246 | helper (or this session after range 1) |

Expected speed (measured, 4 CPU threads, 540×960 8 spp): **deck frames ~9–10 s, macro frames ~12 s** → ~45–50 min per range on a 4-core container.
Settings inside the script: Cycles 8 spp + OIDN, bounces 6/2/2 (transmission 2, transparent 16), motion blur 0.5 (start), persistent data on.

**Package update 11:00 UTC** (md5 above): only S10 (f1526–1810) changed (camera tracks the first stolon, EYES ring/tag on its eye).
Segments rendered from commit e022153 stay valid for every other frame; this session re-renders f1527–1809 and splices it into seg_1489_1980.
