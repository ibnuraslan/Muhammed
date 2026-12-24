# RENDER_READY: WTF-018_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-018_VO.mp3`; transcript `timing/WTF-018_VO.words.json`, 82 words, 0.00–29.06 s, matches WTF2_SCRIPTS.md word for word).

- File: `WTF-018_v201_60fps.blend` (md5 f3b14294fa252ced8c2f363f90a5e3c1, 39 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries, no missing images).
- Total range: **film frames 1–1765 @ 60 fps** (29.42 s). The preview renders every 2nd frame (odd frames) → **883 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–441 | 221 | **this build session (started)** |
| 2 | 443–883 | 221 | helper session |
| 3 | 885–1325 | 221 | helper session |
| 4 | 1327–1765 | 220 | helper session (or this session after range 1) |

Expected speed (measured on 4 CPU threads, heaviest reef frames with the food cloud): **7–15 s/frame** at 4 spp (boat frames are faster), so about 30–50 min per range.
Settings inside the script: Cycles 4 spp + OIDN, bounces 6 (diffuse 2, glossy 2, transmission 4, transparent 16), no motion blur, persistent data on.

**Update 10:31 UTC:** final package md5 f3b14294fa252ced8c2f363f90a5e3c1 (S1 hook re-staged; S4 f1411–1765 re-choreographed:
the dolphin shadows the full-bellied trevally, no empty frames). No helper sessions arrived, so this session renders every range itself
with `scripts/worker.sh` (40-frame chunks, two workers). Segments rendered from older packages are invalid for f1–84 and f1411–1765.
