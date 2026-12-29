# WTF-010_v205 build status (earlier logs: ../WTF-010_v201..v204/STATUS.md)

## Dec 29: director final review of v204 = FAIL on 3 points; everything else passes
1. 4.0-5.25 s: an empty tank with a headless torso -> MAIN's face + the robot in the tank, with hard reframes to and from the motor.
2. 5.5-6.25 s: a yellow-green rectangle. Diagnosed by hiding objects one at a time: the tank's side glass (its fresnel gloss reflected
   his shirt). Fixed to clear glass; the water body is top-face only.
3. White teeth block at 1.25 s and 5.5 s -> darker, rough teeth; mouth-open shapes at 35%.
- Re-render of 484 preview frames started (3 workers, detached).

## 11:00 UTC: v205 DONE and WATCHED
- 484 preview frames re-rendered; the rest is the watched v204 render.
- Watched the final MP4 at 5 fps (`checks/preview_contact_*.jpg`) and zoomed the three fixed moments (`checks/v205_fixed_moments.jpg`):
  1. 4.0-5.25 s: MAIN's face with the robot swimming in the tank, then hard reframes to the motor (5.2 s) and back to MAIN (5.6 s).
  2. 5.5-6.25 s: clear tank glass, no tinted pane (diagnosis in `checks/v205_glass_diagnosis.jpg`: hiding the glass removed the pane).
  3. Mouth at 1.25 s: muted grey teeth, no white block.
- Preview: 1043 frames, 34.77 s, audio peak -6.0 dB, style_check PASS 4/5, no end card, one-line credit over the last 2 s. 2K: 1440x2560.
- Ready for director review. Nothing sent to the client.
