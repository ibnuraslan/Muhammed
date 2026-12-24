# WTF-010_v202 build status (v201's full log: ../WTF-010_v201/STATUS.md)

## 21:20 UTC Dec 24: director review of v201 = FAIL (small)
1. f106-151 (0:01.75-2.5): translucent glass band across MAIN's chest. Fix: B2 camera above the open tank, looking down. No glass
   in the shot.
2. Too many headless torso shots (0:01.5-2.5, 0:13-15, 0:24-25, 0:28-29). Fix: 0:01.5-2.5 now shows no torso (top-down into the tank);
   0:28-29 (button press) is reframed with his face in shot. 0:13-15 (strips in the dish) and 0:24-25 (tweezer macro) keep the dish as
   the subject, with MAIN's body blurred in the background.
3. CC-BY end card: not needed (no CC-BY assets; all CC0).
- Re-render of f97-289 and f1547-1749 started 21:22 (2 workers x 2 threads, same preview settings).

## 21:45 UTC: v202 DONE and WATCHED
- f97-289 and f1547-1749 re-rendered with the fixed camera; the rest is the watched v201 render (same scene, same settings).
- Watched the re-rendered frames frame by frame (`checks/v202_B2_frames.jpg`, `checks/v202_B9_B10_frames.jpg`), and the final MP4 at 0.2 s
  steps with captions (`checks/preview_contact_*.jpg`).
  - B2: no glass band, no torso, the robot and both tails read.
  - B10: MAIN's face is in shot through the button press, and the logo reads.
  - A small edge of the copper field plate sits in the top-left corner around f107-153 (a real tank part); accepted.
- `WTF-010_v202_preview.mp4`: 1043 frames, 34.77 s, audio peak -6.1 dB, style_check PASS 4/5. `WTF-010_v202_2K.mp4`: 1440x2560.
- Packed `WTF-010_v202_60fps.blend`: the v201 scene with the two camera changes only (the v201 render check still applies; settings unchanged).
- Ready for director review. Nothing sent to the client.
