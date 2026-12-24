# RENDER_READY: WTF-005_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-005_VO.mp3`; transcript `timing/WTF-005_VO.words.json`,
checked by ear/transcript: it matches the WTF_SCRIPTS.md text word for word, 82 words, 0.00–28.10 s).

- File: `WTF-005_v201_60fps.blend` (final md5 5dd45b3405a6d1797e2e981e5f1f1330; ranges rendered from 21000be or later, changed ranges re-rendered from the final package) (27.8 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries).
- Total range: **film frames 1–1740 @ 60 fps** (29.0 s). The preview renders every 2nd frame (odd frames) → **870 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–435 | 218 | **this build session (started)** |
| 2 | 437–871 | 218 | helper session started 00:39 UTC |
| 3 | 873–1307 | 218 | helper session (started 00:51 UTC after a retry) |
| 4 | 1309–1740 | 216 | **this build session, after range 1** |

Expected speed (measured, 4 CPU threads): **lab frames ~16 s, micro-world frames 18–25 s** → ~70–85 min per range on a 4-core container.
Settings inside the script: Cycles 8 spp + OIDN, bounces 6/2/2 (transmission 4, transparent 32), motion blur 0.5 (start), persistent data on.

**Use the package from commit 21000be (frozen 00:40 UTC).** Segments rendered from an earlier package are invalid for f437–1740 (S3, S6 changed).
