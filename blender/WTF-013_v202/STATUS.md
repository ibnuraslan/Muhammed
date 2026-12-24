# WTF-013_v202: director review fixes on v201 (v201 kept untouched)

## 13:15 UTC, Dec 24
Director review of v201: FAIL on two points (hook, audio, end card, sky OK). Fixed, re-rendering only the changed span f361–1313
(477 preview frames from the v202 package); every other frame is the v201 render (camera, pose and materials verified unchanged there).
1. **MAIN's hair read as lumpy clay in the reaction close-ups (≈7.5–8.25 s and 12.5–15 s).** The sculpted chunks of the hair mesh
   caught glossy sun highlights with his head bowed. Now: in both reaction shots he lifts his head (as at the end, lean 2–5°, nod
   9–15°), the camera sits at his eye height (as at the end), and the hair shading is softer only inside those two spans (normal ×0.35,
   roughness 0.55–0.85, specular 0.3, strand bump 0.25; constant keys switching on the 2-frame whips f445/f506/f799/f915), so every
   other shot keeps the v201 hair exactly. Same hair mesh, colour and texture.
2. **Weak wide ≈15.25–19.75 s.** S7 "pile of victims" (f918–1086): camera pushed in from the side; the disguised case now fills ≈40 %
   of the frame height, the spider's taps and the wrapped victims stay in frame. S8 "remain inside the web" (f1088–1230): pushed in
   on the case (≈30 % of the frame height), the moth flies in and sticks beside it.
- Checks on v202: style gate on the full preview PASS 5/5; audio peak −6.9 dBFS (unchanged mix); rig limb check 0 hits.
  Watched the assembled preview over 5.7–22.6 s (every 3rd frame, captions in) plus the unchanged rest from the v201 watch.
- Deliverables: `WTF-013_v202_60fps.blend` (31.8 MB, packed, factory-startup), `WTF-013_v202_preview.mp4` (540×960, 28.33 s),
  `WTF-013_v202_2K.mp4` (1440×2560, 67 MB), scripts. The lossless segments are kept local (not pushed, repo size quota);
  `scripts/splice_assemble.sh` rebuilds them from the v201 frames + the v202 re-render.
- Known limit: in S8 a thin out-of-focus-free sliver of MAIN's tee sits at the right frame edge (≈f1100–1230).
