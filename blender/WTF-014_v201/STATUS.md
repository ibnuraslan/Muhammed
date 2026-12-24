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

## 09:36 UTC: first frames watched, two camera fixes, render restarted
- Rig limb check (every 6th frame, arms vs torso, L vs R, hands vs console/bench/bezel): **0 hits** (`checks/rig_limb_check.json`).
- Watched f1-99 and f2001-2109. Fixed: MAIN framed headless at f69-81 (new camera key f78); the end whip passed an empty wall and showed
  the blanket as a blob (f2021-2039; new f2030 key frames the whole couch). Affected frames deleted and the render restarted on the new file.
- Freesound is refused by this session's proxy (403), so the SFX are the CC0 clips already in the repo (WTF-004/006/012), listed in `sfx/SFX_CREDITS.md`.
- A message to the director session was refused by the platform (this session may not message it), so this file is the report.
- Render ETA ~11:50 UTC (2 workers x 2 threads, ~6.8 s/frame combined).
