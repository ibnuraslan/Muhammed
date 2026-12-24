# WTF-014_v201 "A Second Skeleton Inside a Boy": build status

## 09:22 UTC, Dec 24 (T+0:30): PREVIEW BUILD FINAL, RENDERING
- VO: `blender/director/vo/WTF-014_VO.mp3` (34.51 s), transcribed with faster-whisper; matches the WTF-014 script word for word.
  Word timings: `scripts/vo.words.json`. The film is built to them (no retime needed), frames 1-2110.
- Plan: `blender/director/plans/WTF-014_PLAN.md` (visual-storytelling-director, audited, pass 2). Its beat times came from silence detection; the build
  re-anchors every pulse to the real word frames (skeleton f381, mass f633, intestines f693, limbs f887, hair f939, nails f973, spine f1059,
  womb f1297, twin f1344, trapped f1398, tumor f1767, teeth f1878, hair f1926, limbs f1967, skeleton f2024).
- Built as planned (CT gantry + couch, boy lying under an orange blanket with a 3-bone head rig, monitor wall above the bench, tray with the
  cut mass, console). Deviations (simplify rule): no white-coat overlay (MAIN in his mustard tee); no walking (MAIN is already in place);
  the left open-palm gesture was cut (it read as a hand on the bench); the point is an open flat hand and the console press is a flat palm
  (the point preset read as a fist on this rig); the boy has no face expressions (unrigged Tripo mesh; head turns and blanket breathing only).
- Measured preview cost ~5 s/frame (4 threads). Rendering all 1055 preview frames here (2 workers x 2 threads), ETA ~11:00 UTC.
