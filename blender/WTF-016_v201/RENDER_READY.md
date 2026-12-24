# RENDER_READY: WTF-016_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-016_VO.mp3`; transcript `timing/WTF-016_VO.words.json`,
104 words, 0.00–34.62 s, matches WTF2_SCRIPTS.md word for word).

- File: `WTF-016_v201_60fps.blend` (md5 b98bfc50e720566eea4b9518fc9a2088, 92.6 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries,
  no missing images).
- Total range: **film frames 1–2220 @ 60 fps** (37.0 s: VO to f2083, then the 2 s translucent end card over the still-moving last shot).
  The preview renders every 2nd frame (odd frames) → **1110 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Who |
|---|---|---|---|
| 1 | 1–555 | 278 | **this build session (started)** |
| 2 | 557–1111 | 278 | helper |
| 3 | 1113–1667 | 278 | helper |
| 4 | 1669–2220 | 276 | helper (this build session takes it after range 1 if nobody has) |

Expected speed (measured on the packed file, 4 CPU threads, 540×960, 8 spp + OIDN, motion blur): **room frames 12–16 s, beach frames
8–12 s** → about 55–65 min per range on a 4-core container.
