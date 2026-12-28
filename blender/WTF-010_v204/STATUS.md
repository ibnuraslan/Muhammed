# WTF-010_v204 build status (earlier logs: ../WTF-010_v201..v203/STATUS.md)

## 19:00 UTC Dec 28: director full audit of v203 + client rules (no end card, small credit line, MASTER_CHECKLIST.md)
- All 8 audit points are addressed in the build (see README "v204").
- Checked on test stills: dark hair, the double clap, neon outlines on the robot, motor and strips, the V wake on the water, no logo, the
  clap at the end.
- Re-render of 777 preview frames started 18:54 (3 workers x 2 threads, detached). Reused: 266 frames with no change (dish-only and
  build-robot stretches with unchanged cameras).

## 20:45 UTC: v204 DONE and WATCHED (checked against MASTER_CHECKLIST.md)
- Re-rendered 777 + 87 preview frames. 266 frames were reused (dish-only and build-robot stretches with unchanged cameras and no MAIN).
- Fixed while watching: the B4 views after the f374/375 reframe looked across the tank at his trousers and glove; they now look steeply
  down into the water (f375-547 re-rendered).
- Watched the final MP4 at 5 fps (every 6th frame, `checks/preview_contact_*.jpg`) plus the credit frame
  (`checks/credit_line_final_shot.png`). Audit points:
  1. No rings anywhere; neon outlines on the robot, motor, tails, strips, posts, build-robot tails and button, only while named.
  2. Clear double clap at f41 and f59, with the camera pushing in.
  3. Hard reframes at f88/89 and f374/375; the race is top-down on the water.
  4. The robots swim at the water surface with ripples and a V wake (`checks/water_wake_frames.jpg`).
  5. B7 leans and head turns; the palms move with a head shake; the ending lean and double clap.
  6. No logo on the box or mug.
  7. No end card. The film ends on MAIN clapping, and the one-line credit sits over the last 2 s.
  8. Near-black hair.
- Preview: 1043 frames, 34.77 s, audio peak -6.0 dB, 4 kHz high-pass mean -42.2 dB, style_check PASS 5/5. 2K: 1440x2560.
- Known, left as is (background only, or under 0.25 s): fast whips at f973-981 (microscope pass) and f1351-1380 (dish with his trousers
  blurred far behind).
- Ready for director review. Nothing sent to the client.
