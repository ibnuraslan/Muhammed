# RENDER_READY: WTF-009_v201 (split preview render, director protocol)

**Build is final and timed to the client VO** (`blender/director/vo/WTF-009_VO.mp3`, commit 4edf328; transcript
`timing/WTF-009_VO.words.json` matches the WTF_SCRIPTS.md text word for word, 94 words, 0.00–31.24 s).

- File: `WTF-009_v201_60fps.blend` (md5 042c3ee81a91c2baeb642b9a967dc7a5, 27.6 MB, everything packed incl. the VO; opens with `--factory-startup`, no libraries).
- Total range: **film frames 1–2014 @ 60 fps** (33.55 s: VO to f1894 + a 2 s moving tail for the end-card overlay).
  The preview renders every 2nd frame (odd frames) → **1007 frames @ 30 fps**, 540×960.
- Render a range: `./render_range.sh START END` → `segments/seg_START_END.mkv` (ffv1 lossless). Push only the .mkv (frames are git-ignored).

| Range | Film frames | Preview frames | Content | Who |
|---|---|---|---|---|
| 1 | 1–503 | 252 | lab hook + artery (flow, needle, fly to the clot) | **this build session (started)** |
| 2 | 505–1007 | 252 | artery (medicine stalls) + lab (magnet switch-on) | helper |
| 3 | 1009–1511 | 252 | artery (robots flip, medicine to the clot) | helper |
| 4 | 1513–2014 | 251 | lab result (6×) + moving tail | helper (or this session after range 1) |

Expected speed (4 CPU threads, 540×960, 8 spp + OIDN): about 15–20 s per lab frame and 20–30 s per artery frame (measured at 270 px: 4.4 s lab, 6–7 s artery),
so roughly 1.3–1.8 h per range on a 4-core container.
Settings inside the script: Cycles 8 spp + OIDN, bounces 6 (diffuse 2, glossy 2, transmission 4, transparent 16), motion blur 0.5 (start), persistent data on.

**Package update 10:03 UTC:** the S5 control box was made shallower so MAIN's curled fingers clear it (limb check now 0 hits).
Only S5 (f867–1018, range 2) changed. Range 1 (f1–503) is identical in both packages: the box is never in frame there (checked by projection).
Render ranges 2–4 from the current package (md5 6c1d564e…).

**Package update 10:13 UTC (final for ranges 2–4):** clearer glass on the vessel-model tubes (they read as metal before), MAIN's right
hand rests on the control box in S7 (it showed through the clear tubes), "1×" tag moved off the "6×" tag. Limb check f861–2014: 0 hits.
Range 1 artery frames are unaffected; the S1 lab frames (f1–157) show the tubes at the frame edge and are re-rendered from this package by the build session.
**Render ranges 2–4 from md5 042c3ee8….**

**Done 12:12 UTC:** all four segments in (range 1 + S1 re-render here, ranges 2/3/4 from the helpers). S7 f1701–1919 re-rendered here from
the final package md5 b106cdb3dd240d7b79cd5a4c474a3e5e (camera keeps MAIN's head in frame) and spliced into seg_1513_2014 (lossless). Ranges 2 and 3 were rendered from
md5 042c3ee8…, which is identical to the final package in f505–1511 (the final change only touched S7 camera keys after f1700).
