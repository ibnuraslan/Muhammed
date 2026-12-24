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

## 10:55 UTC: watching while rendering; more camera fixes
- Watched f1-583 and f1661-2109. Fixed and re-rendered only the touched ranges:
  - the hair icon was dark on the dark screen (recoloured);
  - the skeleton icon popped after the camera had left the screen (screen held to f2030);
  - B2 frames were mostly white gantry (camera pulled back: boy + MAIN in view);
  - MAIN's set-up jump moved to f308 (he left frame naturally in the whip);
  - the screen-to-face moves panned across empty wall for up to 0.6 s (now a hold + a 12-frame whip: f380-394, f430-444, f1420-1432, f1672-1684, f1735-1748).
- Accepted with a reason: MAIN enters frame headless for 3 preview frames at f61-65 (swing-in); the over-the-shoulder at f317-380 shows the back of
  his head for about 1 s (planned framing, his face follows at f394); in the end whip the blanket shows without the head for about 0.2 s (f2037-2041).
- Render ETA ~12:05 UTC, then assembly with VO, SFX and captions, a watch of the final MP4, the style check and the 2K.

## 12:31 UTC: PREVIEW DONE AND WATCHED
- All 1055 preview frames rendered here (no helper; messaging the director session was refused by the platform). `WTF-014_v201_preview.mp4`
  (540x960, 35.0 s, VO + SFX + captions) and `WTF-014_v201_2K.mp4` assembled with `scripts/assemble.sh`.
- Watched every preview frame on contact pages, and the final MP4 on 0.2 s pages. Later fixes: tray macros held through "limbs" (the face detour
  was cut), hold + whip down to the console, MAIN's mouth-corner keys removed.
- style_check PASS 4/5; limb check 0 hits; audio peak -6.1 dB. Known, unfixed items are listed in README.md.
- Status for FINAL_PACKAGES.md: ON HOLD pending the director's review (not edited from this session).
